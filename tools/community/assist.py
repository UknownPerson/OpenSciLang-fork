"""Suggest bounded, independent contributions from a local activity snapshot."""
from collections import Counter

from lib import UNVERIFIED, tr
from page_parts import plain


# Planning estimates for one step, not the time needed to finish a study.
MINUTES = {"verify": 10, "recheck": 10, "solve": 15, "extend": 5}


def _tasks(a, login, topic):
    w, c = a.w, a.catalog
    live = [x for x in a.items if c.active(x)]
    pending = {x.id: w.pending(x.id) for x in live if not x.claim}
    answers = {s.id for group in pending.values() for s in group}
    # A revision points to the preceding version, not to the original target of the check.
    replies = {w.latest(r.id): target for target, group in w.replies.items()
               for r in group if r.get("result") != "replaces"}
    mine = {x.id for x in a.authored(login)}
    skip = mine | {replies[i] for i in mine if i in replies}
    continued = {x.get("from") for x in live if x.id not in replies}
    attempts = {x.id for x in c.attempts}
    citations = Counter(e.target.id for e in a.edges if "cite" in e.kinds)

    for x in live:
        if x.id in skip or not x.get("by") or (topic and c.topic(x) != topic):
            continue
        impact = citations[x.id]
        if w.shaken_at(x.id):
            yield x, "recheck", (1, -impact), tr(
                "复查一处受影响的引用，检验去掉这项依据后推论是否成立。",
                "Trace one affected citation and test whether the inference survives without it.")
        elif w.broken_at(x.id):
            yield x, "recheck", (1, -impact), tr(
                "独立重做一个有分歧的步骤，再对照双方的假设和结果。",
                "Repeat one disputed step independently, then compare both sets of assumptions and results.")
        elif not x.claim:
            if x.get("call") == "yes" and not pending[x.id]:
                yield x, "solve", (2, -impact), tr(
                    "选取公开征集中的一个特例，检验一种解法或寻找反例。",
                    "Test a proposed approach or seek a counterexample for one case of the open call.")
        elif x.id in answers:
            yield x, "verify", (0, -impact), tr(
                "独立检验待复核解答的一个关键步骤，先记录结果再对照。",
                "Check one key step of the proposed answer independently. Record the result before comparing.")
        elif x.id not in replies:
            if x.get("kind") != "未得到结论" and w.mark(x.id) == UNVERIFIED:
                yield x, "verify", (3 if impact else 5, -impact), tr(
                    "从原始资料独立重做一项检验，先记录结果再与原记录对照。",
                    "Repeat one check from primary sources. Record the result before comparing with the study.")
            if x.id not in continued and (x.id in attempts or x.gap):
                yield x, "extend", (4 if x.id in attempts else 6, -impact), tr(
                    "针对一处局限或待解决问题，设计一个尚未做过的对照。",
                    "Design one new control for a reported limitation or open problem.")


def plan(a, login, minutes=30, topic=None, kind=None, limit=5) -> list[dict]:
    """Choose at most one task per record, breaking ties in Activity's newest-first order."""
    if limit <= 0 or minutes < min(MINUTES.values()):
        return []
    deliverables = {
        "verify": tr("独立步骤、对照结果和未验证范围。", "Independent steps, comparison and untested scope."),
        "recheck": tr("差异所在、证据及其对结论的影响。", "The discrepancy, evidence and effect on the conclusion."),
        "solve": tr("特例、推理依据和仍未解决的部分。", "The case, reasoning and remaining questions."),
        "extend": tr("对照方案、所需数据和判断标准。", "Control design, required data and decision criteria."),
    }
    options = [o for o in _tasks(a, login, topic) if kind is None or o[1] == kind]
    kinds, topics, authors = set(), set(), set()
    rows = []

    def rank(option):
        x, job, priority, _ = option
        return job in kinds, priority, a.catalog.topic(x) in topics, x.get("by").casefold() in authors

    while len(rows) < limit:
        options = [o for o in options if MINUTES[o[1]] <= minutes]
        if not options:
            break
        x, job, _, task = min(options, key=rank)
        top = a.catalog.topic(x)
        rows.append(dict(id=x.id, topic=top, kind=job, minutes=MINUTES[job],
                         author=plain(x.get("by")), title=plain(x.name()), task=task, deliverable=deliverables[job]))
        minutes -= MINUTES[job]
        kinds.add(job)
        topics.add(top)
        authors.add(x.get("by").casefold())
        options = [o for o in options if o[0] != x]
    return rows
