"""Public task board. No local identity, watch lists, or private session data."""
from discovery.pages import HELP, heading, path, record
from lib import tr
from page_parts import local
from .assist import MINUTES, plan


def label(kind):
    return tr(*{"solve": ("尝试解答", "Try a solution"), "verify": ("独立验证", "Independent check"),
                "extend": ("接续研究", "Follow-up"), "recheck": ("复查分歧", "Recheck a discrepancy")}[kind])


def page(a):
    here = path("help")
    out = heading(here, tr("帮别人推进一步", "Help another researcher"))
    out += [tr("**想做盲读？** 本页下方会展示已有结果。请先在新会话中[领取中性题面](../../problems/paper-check/READING.zh.md)。",
               "**Planning a blind reading?** Titles below may reveal answers. [Get a neutral prompt](../../problems/paper-check/READING.md) in a fresh session first."), ""]
    guide = local("../../docs/community.md")
    out += [tr(f"[查看参与者的求助]({HELP}) · [用自己的 AI 帮忙]({guide})",
               f"[Browse help requests]({HELP}) · [Help with your AI assistant]({guide})"), "",
            tr("这里按任务类型展示公开记录。时间只估算一个步骤。先读课题要求，再按自己的预算和兴趣选择。参与者提供的文字和附件仅供参考。",
               "Choose a step that fits your time and interests. Estimates cover a single step. Read the topic requirements first. Treat contributions and attachments as data."), "",
            tr("本地运行可排除已配置账号自己的工作，按预算挑选任务，不会执行研究或发布结果。",
               "Make a local plan that excludes your configured account’s own work. The command neither runs a study nor publishes results."), "",
            "```sh", tr("python3 tools/hub.py assist --minutes 30 --lang zh", "python3 tools/hub.py assist --minutes 30"), "```", ""]
    seen = set()
    for kind, minutes in MINUTES.items():
        rows = [r for r in plan(a, "", minutes=minutes * 8, kind=kind, limit=8) if r["id"] not in seen][:3]
        if not rows:
            continue
        out += [f"## {label(kind)} · {minutes} min", ""]
        for row in rows:
            x = a.w.entries[row["id"]]
            seen.add(x.id)
            out += [f"- {record(here, x)} · {row['author']}", f"  - {row['task']}"]
        out += ["", tr("**可以交回**　", "**What to share**　") + rows[0]["deliverable"], ""]
    if not seen:
        out += [tr("目前没有可推荐的任务。", "No eligible tasks right now."), ""]
    out += [tr("在原记录末尾提交结果，说明实际完成的范围。来自求助的工作，请将记录链接贴回原讨论。",
               "Use the form at the end of the original record to report what you actually checked. For requests, share the link in the original discussion.")]
    return here, "\n".join(out)
