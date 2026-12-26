"""检查一个 PR：通过则合并，未通过则评论说明原因。PR 的内容只作为数据读取，不会运行。"""
import os, subprocess, sys
from common import REPO, ROOT, api, bullets, notify, reply_language, say
import check as checker
from page_parts import safe
from lib import tr, use
from submission import message

FAILED, HUMAN, STALE, DENIED = 3, 4, 5, 6  # 返回给 scan.py 的结果，其他非零值表示程序出错


def merge_permission_error(error):
    """只识别合并接口的明确权限错误。限流也可能返回 403。"""
    text = str(error).lower()
    return ("http 403" in text and "rate limit" not in text
            and ("resource not accessible by integration" in text
                 or "resource not accessible by personal access token" in text
                 or "without `workflows` permission" in text))


def main(n, sha, author):
    pr = api(f"repos/{REPO}/pulls/{n}")
    if pr["state"] != "open" or pr["draft"] or pr["base"]["ref"] != "main" or pr["head"]["sha"] != sha:
        sys.exit(STALE)  # 扫描后已更新，不能对这个版本继续操作
    title = pr["title"]
    use(reply_language(title))
    res = checker.run("HEAD", sha, author)
    if res["errors"]:
        say(n, message(sha, "failure", tr(
            f"**检查未通过，请修改以下内容后重新推送到同一分支：**\n\n{bullets(res['errors'])}\n\n在本地运行 `python3 tools/hub.py check` 可以得到相同的结果。",
            f"**The check failed. Fix the following and push to the same branch again:**\n\n{bullets(res['errors'])}\n\nRunning `python3 tools/hub.py check` locally gives the same result.")))
        sys.exit(FAILED)
    if res["human"]:
        say(n, message(sha, "pending", tr(
            f"**检查未发现错误。以下改动需要维护者审核后合并：**\n\n{bullets(res['human'])}",
            f"**The check found no errors. The following changes must be reviewed by a maintainer before merging:**\n\n{bullets(res['human'])}")))
        sys.exit(HUMAN)
    # 用普通合并，保留作者原来的提交
    # 带上 sha：检查后如有新的推送，GitHub 会拒绝合并
    try:
        result = api(f"repos/{REPO}/pulls/{n}/merge", "PUT", sha=sha, merge_method="merge",
                     commit_title=f"{safe(title, 100)} (#{n})", commit_message="")
    except RuntimeError as exc:
        if merge_permission_error(exc):
            sys.exit(DENIED)
        raise
    if not result.get("merged"):
        sys.exit(1)  # 请求未完成，交由扫描器重试
    subprocess.run(["git", "pull", "-q", "--ff-only", "origin", "main"], cwd=ROOT, check=True)
    try:
        notify(res["added"], n)
    except (OSError, RuntimeError, ValueError) as e:
        print(f"::warning::PR #{n} 已合并，发送引用通知时出错：{type(e).__name__}")


if __name__ == "__main__":
    main(int(os.environ["PR"]), os.environ["HEAD_SHA"], os.environ["AUTHOR"])
