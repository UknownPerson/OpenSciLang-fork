"""投稿检查与 hub.py result 共用的提交状态、评论格式。"""
NAME = "Submission check"
NAMES = {NAME, "自动检查"}
BOT = "github-actions[bot]"
CLOSED = "Closed without merging / 已关闭，未合并"


def checks(statuses):
    """GitHub 按从新到旧的顺序返回状态。只认本项目 Bot 写入的检查。"""
    return [s for s in statuses if s["context"] in NAMES and (s.get("creator") or {}).get("login") == BOT]


def message(sha, state, text):
    return f"<!-- 自动检查 {sha} {state} -->\n**`{sha[:10]}`** {text}"


def latest_message(comments, sha, state):
    """没有标明版本的旧评论无法判断归属，不能用来指导用户修改新提交。"""
    marker = f"<!-- 自动检查 {sha} {state} -->"
    for c in reversed(comments):
        if c["user"]["login"] == BOT and (c.get("body") or "").startswith(marker):
            return c["body"][len(marker):].strip()
    return ""
