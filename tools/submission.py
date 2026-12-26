"""投稿检查与 hub.py result 共用的提交状态、评论格式。"""
NAME = "Submission check"
NAMES = {NAME, "自动检查"}
BOT = "github-actions[bot]"
CLOSED = "Closed without merging / 已关闭，未合并"
MERGE_DENIED = "Checks passed, merge denied (403). Maintainer needed / 投稿检查通过，机器人合并权限不足，需维护者处理"


def checks(statuses):
    """GitHub 按从新到旧的顺序返回状态。只认本项目 Bot 写入的检查。"""
    return [s for s in statuses if s["context"] in NAMES and (s.get("creator") or {}).get("login") == BOT]


def for_pr(statuses, pr):
    """同一 SHA 可用于多个 PR。没有链接的旧状态只在 PR 的存续时间内有效。"""
    def belongs(s):
        if s.get("target_url"):
            return s["target_url"] == pr.get("html_url")
        at = s.get("created_at")
        return not at or (pr.get("created_at", "") <= at and (not pr.get("closed_at") or at <= pr["closed_at"]))
    return [s for s in statuses if belongs(s)]


def message(sha, state, text):
    return f"<!-- 自动检查 {sha} {state} -->\n**`{sha[:10]}`** {text}"


def latest_message(comments, sha, state):
    """没有标明版本的旧评论无法判断归属，不能用来指导用户修改新提交。"""
    marker = f"<!-- 自动检查 {sha} {state} -->"
    for c in reversed(comments):
        if c["user"]["login"] == BOT and (c.get("body") or "").startswith(marker):
            return c["body"][len(marker):].strip()
    return ""
