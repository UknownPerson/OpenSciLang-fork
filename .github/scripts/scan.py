"""逐个检查尚未检查过当前版本的 PR，并将结果写入提交状态。有新的推送时会重新检查。"""
import os, re, subprocess, sys
from common import REPO, ROOT, api, pages

NAME, MAX = "Submission check", 30
NAMES = {NAME, "自动检查"}  # 以前使用的名称


def seen(sha):
    return any(s["context"] in NAMES for s in pages(f"repos/{REPO}/commits/{sha}/statuses"))


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def look(pr):
    """检查一个 PR。返回 (状态, 说明)；检查未能完成时返回 None，留待下次。"""
    n, sha = pr["number"], pr["head"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha) or git("fetch", "-q", "--no-recurse-submodules", "origin", f"refs/pull/{int(n)}/head").returncode or git("cat-file", "-e", f"{sha}^{{commit}}").returncode:
        return None
    # 每个 PR 在单独的进程中检查，互不影响
    env = {**os.environ, "PR": str(n), "HEAD_SHA": sha, "AUTHOR": pr["user"]["login"]}
    code = subprocess.run([sys.executable, ".github/scripts/handin.py"], cwd=ROOT, env=env, timeout=300).returncode
    return {0: ("success", "Passed and merged / 检查通过，已合并"), 3: ("failure", "Failed, see comments / 检查未通过，详见评论"), 4: ("pending", "Needs maintainer review / 需要维护者审核")}.get(code)


def main():
    merged, broken, done = False, [], 0
    for pr in pages(f"repos/{REPO}/pulls?state=open&base=main&sort=created&direction=asc"):
        if done >= MAX:
            break
        if pr["draft"] or seen(pr["head"]["sha"]):
            continue
        done += 1
        try:
            got = look(pr)
        except subprocess.TimeoutExpired:
            got = None
        if not got:
            broken.append(pr["number"])
            continue
        merged = merged or got[0] == "success"
        api(f"repos/{REPO}/statuses/{pr['head']['sha']}", "POST", state=got[0], context=NAME, description=got[1])
    if merged:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("merged=true\n")
    if broken:
        print("以下 PR 未能完成检查，下次重试：", broken)


if __name__ == "__main__":
    main()
