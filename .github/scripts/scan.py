"""检查开放的 PR，把每次结果绑定到实际检查的提交。只在主仓库运行。"""
import os, re, subprocess, sys
from common import REPO, ROOT, api, pages, reply_language, say
from lib import tr, use
from submission import CLOSED, MERGE_DENIED, NAME, checks, for_pr, message

MAX, ATTEMPTS = 30, 3
RETRY_PR = os.environ.get("RETRY_PR", "")
COMMENT_AT = os.environ.get("COMMENT_AT", "")
PASSED = ("success", "Passed and merged / 检查通过，已合并")
FAILED = ("failure", "Failed, see comments / 检查未通过，详见评论")
HUMAN = ("pending", "Needs maintainer review / 需要维护者审核")
DENIED = ("pending", MERGE_DENIED)
STALE = ("skip", "")


def history(sha):
    return checks(pages(f"repos/{REPO}/commits/{sha}/statuses"))


def record(sha, state, description, *, number):
    api(f"repos/{REPO}/statuses/{sha}", "POST", state=state, context=NAME, description=description,
        target_url=f"https://github.com/{REPO}/pull/{number}")


def pull(number):
    return api(f"repos/{REPO}/pulls/{int(number)}")


def retry_count(prior, requested):
    """返回此前连续中断的次数。None 表示无需检查，人工审核不能用评论跳过。"""
    if not prior or prior[0].get("description") == CLOSED:
        return 0
    state = prior[0]["state"]
    if state == "failure":
        return 0 if requested else None
    if state != "error":
        return None
    count = 0
    for s in prior:
        if s["state"] != "error":
            break
        count += 1
    return count if count < ATTEMPTS or requested else None


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=60)


def look(pr):
    """每个 PR 在独立进程中检查，不检出 PR 的代码。"""
    n, sha = pr["number"], pr["head"]["sha"]
    # 上一个 PR 可能已经在远端合并，但响应超时或本地同步中断。
    # 未能更新主分支时，不允许用旧的记录集合检查下一个 PR。
    if git("pull", "-q", "--ff-only", "origin", "main").returncode:
        return None
    if git("fetch", "-q", "--no-recurse-submodules", "origin", f"refs/pull/{int(n)}/head").returncode:
        return None
    fetched = git("rev-parse", "FETCH_HEAD")
    if fetched.returncode:
        return None
    if fetched.stdout.strip() != sha:
        return STALE
    env = {**os.environ, "PR": str(n), "HEAD_SHA": sha, "AUTHOR": pr["user"]["login"]}
    code = subprocess.run([sys.executable, ".github/scripts/handin.py"], cwd=ROOT, env=env, timeout=300).returncode
    return {0: PASSED, 3: FAILED, 4: HUMAN, 5: STALE, 6: DENIED}.get(code)


def merge_denied(n, sha):
    """给当前版本留下明确的处理方式。评论或差异查询失败也不应再次尝试合并。"""
    print(f"::warning::PR #{n} 投稿检查通过，GitHub 拒绝机器人合并（HTTP 403），请维护者审核合并")
    text = tr("**投稿检查已通过。GitHub 拒绝机器人自动合并（HTTP 403）。**\n\n"
              "请维护者核对后手动合并。投稿者无需重做研究或重复请求检查。",
              "**Submission checks passed. GitHub denied the bot permission to merge (HTTP 403).**\n\n"
              "A maintainer can review and merge this PR manually. No need to redo the research or request another check.")
    try:
        workflows_changed = git("diff", "--quiet", "--no-ext-diff", "--no-textconv", "HEAD", sha,
                                "--", ".github/workflows").returncode == 1
    except (OSError, subprocess.TimeoutExpired):
        workflows_changed = False
    if workflows_changed:
        guide = f"https://github.com/{REPO}/blob/main/"
        text += tr("\n\n此分支与 main 的工作流版本不同，可能影响自动合并。若使用项目工具投稿，"
                   f"也可按[同步说明]({guide}zh/CONTRIBUTING.md#自动合并遇到-403)将原投稿变基到最新 main，更新同一个 PR。",
                   "\n\nThe workflow files differ from main, which can prevent automatic merging. "
                   f"If you used the project tools, you can also [rebase your submission]({guide}CONTRIBUTING.md#merge-denied-with-403) "
                   "onto the latest main and update this PR.")
    try:
        say(n, message(sha, "pending", text))
    except (RuntimeError, OSError, subprocess.TimeoutExpired):
        print(f"::warning::PR #{n} 无法发布合并权限提示，仍将写入等待维护者的状态")
    return DENIED


def interrupted(pr, count, *, denied=False):
    """异常可能发生在合并之后。先确认实际状态，再决定是否需要重试。"""
    n, sha = pr["number"], pr["head"]["sha"]
    current = pull(n)
    if current["head"]["sha"] != sha:
        return STALE
    if current.get("merged"):
        return PASSED
    if current["state"] != "open" or current["draft"] or current["base"]["ref"] != "main":
        return STALE
    use(reply_language(current["title"]))
    if denied:
        return merge_denied(n, sha)
    if count < ATTEMPTS:
        text = tr("检查或合并中断，下次扫描会自动重试。无需重新提交。",
                  "The check or merge was interrupted. The next scan will retry automatically.")
        desc = "Interrupted, will retry / 检查中断，将自动重试"
    else:
        text = tr("检查或合并多次中断，已停止自动重试。请检查合并冲突或联系维护者。如需重查，请在此单独发送 `/retry`。",
                  "Automatic retries stopped. Check for merge conflicts or contact a maintainer. To retry, post `/retry` here on its own.")
        desc = "Interrupted, use /retry / 检查中断，可用 /retry 重查"
    if count in (1, ATTEMPTS):
        try:
            say(n, message(sha, "error", text))
        except (RuntimeError, OSError, subprocess.TimeoutExpired):
            # 评论服务异常时仍要保留提交状态，避免重试计数归零。
            print(f"::warning::PR #{n} 暂时无法发送中断通知")
    return "error", desc


def sync_closed(pr, open_heads=None):
    """只更新已关闭 PR 的原提交。批准但尚未合并的 PR 仍需维护者处理。"""
    if pr["state"] != "closed" or pr["base"]["ref"] != "main":
        return
    sha = pr["head"]["sha"]
    # GitHub 状态属于提交。关闭旧 PR 不能覆盖同一提交在新 PR 中的最新状态。
    prior = for_pr(history(sha)[:1], pr)
    if not prior or prior[0]["state"] not in ("pending", "error"):
        return
    # 即便最后一条状态来自这个 PR，同一 SHA 仍可能有另一条投稿在等待审核。
    if open_heads is None:
        open_heads = {p["head"]["sha"] for p in pages(f"repos/{REPO}/pulls?state=open&base=main")}
    if sha in open_heads:
        return
    if pr.get("merged_at"):
        record(sha, "success", "Merged after review / 已审核合并", number=pr["number"])
    else:
        record(sha, "failure", CLOSED, number=pr["number"])


def reconcile(open_heads):
    if os.environ.get("GITHUB_EVENT_NAME") in ("schedule", "workflow_dispatch"):
        # 补偿漏掉的关闭事件，限制每轮的 API 开销。
        for pr in api(f"repos/{REPO}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=30"):
            sync_closed(pr, open_heads)


def scan(pr):
    n, sha = pr["number"], pr["head"]["sha"]
    if pr["draft"] or not re.fullmatch(r"[0-9a-f]{40}", sha):
        return False
    prior = for_pr(history(sha), pr)
    # 排队期间已完成的检查，不应被更早发出的 /retry 再次触发。
    requested = str(n) == RETRY_PR
    if COMMENT_AT and prior and COMMENT_AT <= prior[0].get("created_at", ""):
        requested = False
    count = retry_count(prior, requested)
    if count is None:
        return False
    try:
        got = look(pr)
    except (subprocess.TimeoutExpired, OSError):
        got = None
    if got == DENIED:
        got = interrupted(pr, count + 1, denied=True)
    elif not got:
        print(f"::warning::PR #{n} 检查中断（第 {count + 1} 次）")
        got = interrupted(pr, count + 1)
    if got[0] == "success":
        # 后续 PR 或写状态失败也不应丢失页面更新。
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("merged=true\n")
    if got != STALE:
        record(sha, *got, number=n)
    return True


def main():
    # 工作流名称只用于定位 PR，合并事实、分支和 SHA 必须从主仓库重新读取。
    closed = re.fullmatch(r"PR #(\d+) closed", os.environ.get("ARRIVAL", ""))
    if closed:
        sync_closed(pull(closed[1]))
        return
    prs = pages(f"repos/{REPO}/pulls?state=open&base=main&sort=created&direction=asc")
    prs.sort(key=lambda p: str(p["number"]) != RETRY_PR)
    done, broken = 0, []
    for pr in prs:
        if done >= MAX:
            break
        n = pr["number"]
        try:
            done += scan(pr)
        except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as e:
            print(f"::error::PR #{n} 未能完成检查或写入结果：{type(e).__name__}")
            broken.append(n)
    reconcile({p["head"]["sha"] for p in prs})
    if broken:
        sys.exit(f"以下 PR 未能完成检查：{broken}")


if __name__ == "__main__":
    main()
