"""检查一个 PR：通过则合并，未通过则评论说明原因。PR 的内容只作为数据读取，不会运行。"""
import os, subprocess, sys
from common import REPO, ROOT, api, bullets, notify, say
import check as checker
from build import safe
from lib import language, tr, use

N, SHA, AUTHOR = (os.environ[k] for k in ("PR", "HEAD_SHA", "AUTHOR"))
FAILED, HUMAN = 3, 4  # 返回给 scan.py 的结果；其他非零值表示程序出错
MARK = "<!-- 自动检查 -->"


def main():
    title = api(f"repos/{REPO}/pulls/{N}")["title"]
    use(language(title))  # 使用提交者的语言回复
    res = checker.run("HEAD", SHA, AUTHOR)
    if res["errors"]:
        say(N, tr(f"{MARK}\n**检查未通过，请修改以下内容后重新推送到同一分支：**\n\n{bullets(res['errors'])}\n\n在本地运行 `python3 tools/hub.py check` 可以得到相同的结果。",
                  f"{MARK}\n**The check failed. Fix the following and push to the same branch again:**\n\n{bullets(res['errors'])}\n\nRunning `python3 tools/hub.py check` locally gives the same result."))
        sys.exit(FAILED)
    if res["human"]:
        say(N, tr(f"{MARK}\n**检查未发现错误。以下改动需要维护者审核后合并：**\n\n{bullets(res['human'])}",
                  f"{MARK}\n**The check found no errors. The following changes must be reviewed by a maintainer before merging:**\n\n{bullets(res['human'])}"))
        sys.exit(HUMAN)
    # 用普通合并，保留作者原来的提交
    # 带上 sha：检查后如有新的推送，GitHub 会拒绝合并
    try:
        api(f"repos/{REPO}/pulls/{N}/merge", "PUT", sha=SHA, merge_method="merge", commit_title=f"{safe(title, 100)} (#{N})", commit_message="")
    except RuntimeError as e:
        print(e)
        say(N, tr(f"{MARK}\n**检查已通过，但合并失败。** 可能存在同名文件，或检查后又有新的推送。请运行 `python3 tools/hub.py start` 创建新分支后重新提交。",
                  f"{MARK}\n**The check passed, but merging failed.** A file with the same name may exist, or there may have been a new push after the check. Run `python3 tools/hub.py start` to create a new branch, then submit again."))
        sys.exit(FAILED)
    subprocess.run(["git", "pull", "-q", "--ff-only", "origin", "main"], cwd=ROOT, check=True)
    notify(res["added"], int(N))


if __name__ == "__main__":
    main()
