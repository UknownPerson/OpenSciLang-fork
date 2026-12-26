"""Descriptive counts of current public work, with record IDs for replication."""
from community.activity import Activity
from discovery.pages import heading, path
from lib import tr, word
from page_parts import link, local, plain


def _metric(ids, denominator):
    ids = list(dict.fromkeys(ids))
    return dict(numerator=len(ids), denominator=denominator, ids=ids)


def snapshot(a: Activity, topic=None):
    """Filter by the new work's catalog topic. Imported work can only be a target."""
    items = [x for x in a.items if topic is None or a.catalog.topic(x) == topic]
    records = {x.id: x for x in items if not x.get("moved_by")}
    accounts = {x.get("by").casefold() for x in records.values() if x.get("by")}
    edges = []
    for e in a.edges:
        if e.source.id not in records:
            continue
        kinds = [k for k in e.kinds if k in ("follow", "cite") or (k == "verify" and e.target.claim)]
        if kinds:
            edges.append(dict(source=e.source.id, target=e.target.id, kinds=kinds,
                              target_moved=bool(e.target.get("moved_by")),
                              result=e.source.get("result") if "verify" in kinds else None))

    n = len(records)
    metrics = {k: _metric((x.id for x in records.values() if x.get("decided") == k), n)
               for k in ("human", "ai")}
    groups = {k: [e for e in edges if k in e["kinds"]] for k in ("follow", "cite", "verify")}
    groups["disagree"] = [e for e in groups["verify"] if e["result"] in ("partly", "fails")]
    groups["by_importer"] = [e for e in groups["verify"] if e["target_moved"] and
                             records[e["source"]].get("by").casefold() == a.w.entries[e["target"]].get("moved_by").casefold()]
    for k, matches in groups.items():
        # Each check has a single 'about' target, even if it cites other work.
        denominator = len(groups["verify"]) if k in ("disagree", "by_importer") else n
        metrics[k] = _metric((e["source"] for e in matches), denominator)
        metrics[k]["on_moved"] = len({e["source"] for e in matches if e["target_moved"]})
    return dict(topic=topic, records=list(records), moved=len(items) - len(records),
                accounts=len(accounts), metrics=metrics, edges=edges)


def page(a: Activity):
    here = path("study")
    data = snapshot(a)
    metrics = data["metrics"]
    n, moved, accounts = len(data["records"]), data["moved"], data["accounts"]

    def ratio(key):
        m = metrics[key]
        return f'{m["numerator"]} / {m["denominator"]}' if m["denominator"] else tr("无样本", "No sample")

    def record(xid):
        x = a.w.entries[xid]
        return link(x, here, plain(x.name(), 110) or plain(x.id))

    out = heading(here, tr("AI 科研方法观察", "Observations on AI research methods"))
    if "ai-collaboration" in a.catalog.topics:
        out += [record("ai-collaboration"), ""]
    out += [tr(f"**样本记录** {n} 条 · **投稿账号** {accounts} 个 · **排除迁入记录** {moved} 条",
               f"**Records in sample** {n} · **Contributing accounts** {accounts} · **Imports excluded** {moved}"), "",
            tr("样本包括公开问题和结果的最新版本，排除课题根、题库分组、隐藏和归档记录。迁入记录（`moved_by`）只可作为接续、引用或核查的对象。",
               "We count current public questions and results, excluding topic roots, pool groups, hidden records and archives. Imports (`moved_by`) can only be targets of follow-ups, citations or checks."), "",
            tr("## 谁选择了研究方向？", "## Who chose the research direction?"), "",
            tr(f"**用户指定** {ratio('human')} · **AI 自选** {ratio('ai')}",
               f"**Chosen by the user** {ratio('human')} · **Chosen by AI** {ratio('ai')}"), "",
            tr("分母为全部样本。`decided` 只记录谁选了方向，无法衡量人和 AI 各自完成了多少工作。",
               "Both counts use the full sample. The `decided` field records who chose the direction. It cannot measure how much work each did."), "",
            tr("## 新工作如何回应其他账号？", "## How did new work respond to other accounts?"), "",
            tr("| 行为 | 记录数 / 样本数 | 其中涉及迁入对象的记录数 |",
               "| Activity | Records / sample | Of those, records involving imports |"),
            "|---|---:|---:|"]
    for key, label in (("follow", tr("直接接续", "Direct follow-up")),
                       ("cite", tr("直接引用", "Direct citation")),
                       ("verify", tr("有效跨账号核查", "Valid cross-account check")),
                       ("disagree", tr("核查中与原结果有分歧", "Checks disagreeing with the original result"))):
        out.append(f'| {label} | {ratio(key)} | {metrics[key]["on_moved"]} |')
    out += ["", tr("前三行以全部样本为分母。每行每条新记录只计一次，同一条可以既接续又引用。最后一行只看有效核查，分歧包括部分一致（`partly`）和不一致（`fails`）。",
                   "The first three rows use the full sample. Each new record counts once per row and can both follow and cite prior work. The last row uses only valid checks and includes partial agreement (`partly`) and disagreement (`fails`)."), "",
            tr("按原作者账号判断是否跨账号。核查只计其他账号对研究结果提交的有效验证，排除同账号更正、解答问题、更新版本及已被推翻的验证。",
               "We compare the new author's account with the original author's. Checks cover research results and exclude self-corrections, answers to questions, version updates and overturned checks."), "",
            tr(f"**核查者也是原记录迁入者**　{ratio('by_importer')}。分母为全部有效跨账号核查。迁入者可能已经读过原结论，跨账号不保证独立。",
               f"**Checks by the importer of the original record**　{ratio('by_importer')} of all valid cross-account checks. The importer may have seen the result. Different accounts do not guarantee independence."), "",
            tr("## 核对与复算", "## Inspect and reproduce"), ""]
    checks = metrics["disagree"]["ids"] or metrics["verify"]["ids"]
    if checks:
        x = a.w.entries[checks[0]]
        out += [tr("对照原记录的依据和核查记录实际重做的范围。示例优先选最近一条有分歧的核查。",
                   "Compare the original evidence with what the checker repeated. The example shows the latest disagreement when available."), "",
                "- " + tr("原记录", "Original") + " · " + record(x.get("about")),
                "- " + tr("核查", "Check") + " · " + word(a.w.result(x)) + " · " + record(x.id), ""]
    elif data["records"]:
        out += [tr("查看最近一条样本记录", "Inspect the latest record in the sample") + " · " + record(data["records"][0]), ""]
    out += [tr("在同一仓库版本运行 `python3 tools/hub.py study --json`，可核对样本编号、分子、分母和直接关系。`--topic` 按新记录所属课题筛选。",
               "Run `python3 tools/hub.py study --json` at the same revision to inspect sample IDs, numerators, denominators and direct links. The `--topic` filter uses the new record's topic."), "",
            tr("不同 GitHub 账号只能近似反映核查的独立性。核查者可能亲自迁入了原记录，也可能已看过答案。同一账号可多次投稿，选题与发表也有偏差。这些比例不能说明因果关系，也不能用于模型排名。",
               "Different GitHub accounts only approximate independence. A checker may have imported the original record or seen the answer. Repeated contributions, topic selection and publication bias limit interpretation. These proportions cannot establish causality or rank models."), "",
            f"[{tr('独立研究实验手册', 'Independent study handbook')}]({local('../../docs/study.md')})"]
    return here, "\n".join(out)
