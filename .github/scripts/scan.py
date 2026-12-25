"""把开着的、当前版本还没查过的 PR 逐个查一遍。查过的版本会在提交上留一个“交回”标记，推了新内容才会再查。"""
import os, re, subprocess, sys
from common import REPO, ROOT, api, pages

NAME, MAX = "交回", 30


def seen(sha):
    return any(s["context"] == NAME for s in pages(f"repos/{REPO}/commits/{sha}/statuses"))


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def look(pr):
    """查一个 PR。返回 (标记, 说明)；这次没能查成就返回 None，下次再查。"""
    n, sha = pr["number"], pr["head"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha) or git("fetch", "-q", "--no-recurse-submodules", "origin", f"refs/pull/{int(n)}/head").returncode or git("cat-file", "-e", f"{sha}^{{commit}}").returncode:
        return None
    # 每个 PR 单独跑一次，一个出错不影响别的
    env = {**os.environ, "PR": str(n), "HEAD_SHA": sha, "AUTHOR": pr["user"]["login"]}
    code = subprocess.run([sys.executable, ".github/scripts/handin.py"], cwd=ROOT, env=env, timeout=300).returncode
    return {0: ("success", "通过，已合并"), 3: ("failure", "没通过，看留言"), 4: ("pending", "要等人看过才能合并")}.get(code)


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
        print("这几个没能查成，下次再查：", broken)


if __name__ == "__main__":
    main()
