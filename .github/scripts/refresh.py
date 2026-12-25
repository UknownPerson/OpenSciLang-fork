"""在 Actions 的独立检出中更新页面。推送冲突时等待，再按最新主分支重建。"""
import os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check).returncode


def main():
    for delay in (0, 2, 4, 8, 16, 32):
        if delay:
            print(f"::warning::页面推送未成功，{delay} 秒后从最新 main 重建", flush=True)
            time.sleep(delay)
        git("fetch", "-q", "origin", "main")
        # 放弃上次未推送的生成提交，不把旧页面合并进新的研究记录。
        git("switch", "-q", "--detach", "FETCH_HEAD")
        subprocess.run([sys.executable, "tools/build.py"], cwd=ROOT, check=True)
        git("add", "-A")
        if git("diff", "--cached", "--quiet", check=False) == 0:
            return
        git("commit", "-q", "-m", "Update pages")
        if git("push", "-q", "origin", "HEAD:main", check=False) == 0:
            return
    sys.exit("页面重建后仍无法推送，请检查 main 并重新运行 Update pages。")


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true":
        sys.exit("此脚本仅供 GitHub Actions 在独立检出中运行。")
    main()
