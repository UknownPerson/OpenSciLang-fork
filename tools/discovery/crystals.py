"""Evidence-sensitive synthesis for the 3D Lennard-Jones problem.

The seed is a reading of particular immutable records, never a list of verdicts.
New submissions can declare a comparable bound in Evidence. Free text, including
a verifier's title, must never set an extremum.
"""
from decimal import Decimal
import re

from lib import PARTIAL, UNVERIFIED, code_blocks, tr, word

TOPIC = "crystals"
AGREES = "已验证，结果一致"
# Scope of this reading. Later unclassified results must stay visible for triage.
READ_THROUGH = "20261228-065043"
# Approximation in the topic background, not a certified optimum. Reserve the
# rounding neighbourhood for manual inspection, including possible breakthroughs.
HCP = Decimal("-8.611070")

# id, lower bound for all finite configurations, method (zh, en).
BOUNDS = {
    "crystal-baseline": ("-9.177267110", "基准证书", "Baseline certificate"),
    "crystal-two-point-limit": ("-9.144302472", "两点法", "Two-point certificate"),
    "lj-fixed-80": ("-9.131675567", "固定尺度，80 次", "Fixed scale, degree 80"),
    "20261226-142502-gavinnull-19fa": ("-9.131675567", "80 次证书 · Lean", "Degree 80 in Lean"),
    "lj-neighbor-shell": ("-9.115582910", "共同邻居", "Common neighbours"),
    "20261226-151820-uknownperson-5100": ("-9.115582910", "共同邻居 · Lean", "Common neighbours in Lean"),
    "lj-three-harmonic": ("-9.128074639674", "三点角矩与删点", "Angular moments and deletion"),
    "lj-weighted-centres": ("-9.109469743212", "加权共同中心", "Weighted centres"),
    "lj-lean-weighted": ("-9.109469743212", "加权共同中心 · Lean", "Weighted centres in Lean"),
}
# Ceilings for the *continuous* positive-definite method. Smaller is stronger.
CEILINGS = {
    "20261227-031208-gavinnull-13c8": ("-9.124145925245", "R36 证书", "R36 certificate"),
    "lj-r36-fft-check": ("-9.124146198961", "R36 再缩放", "Rescaled R36"),
}
CONTEXT = {
    "lj-pd-supremum": (
        "原记录报告，去掉连续性假设不会提高两点法的上确界。推广到不连续函数需另核此步。",
        "Removing continuity reportedly leaves the two-point supremum unchanged. Extending the ceiling requires this separate argument."),
    "lj-hcp-profile": (
        "优化两参数六方密堆积（HCP）给出了比较基准。任意排列能否更低，仍需全局论证。",
        "Optimising two-parameter hexagonal close packing (HCP) gives a reference. Other arrangements still require a global argument."),
    "lj-hcp-waves": (
        "局部稳定性结果覆盖任意超胞，要求对齐后近邻向量的变化不超过 12.5%。更大形变仍需单独检验。",
        "The local stability result covers arbitrary supercells with changes of at most 12.5% in aligned nearest-neighbour vectors. Larger distortions need a separate test."),
    "lj-four": (
        "四原子胞的 12,000 次搜索未见低于 HCP 的排列。局部稳定界只覆盖给定邻域。",
        "A search with 12,000 starts in four-atom cells found no improvement on HCP. Local bounds cover only the specified neighbourhoods."),
    "20261226-172651-ephemeral6-f24e": (
        "五、六原子胞共 18,000 次搜索未见低于 HCP 的排列。未搜索的构型仍可能给出反例。",
        "Across 18,000 searches in five- and six-atom cells, no arrangement beat HCP. Untested configurations could still yield a counterexample."),
}

PREFIX = "LJ12-6/3D all-N E/N >= "
DECLARATION = re.compile(re.escape(PREFIX) + r"(-[0-9]{1,3}\.[0-9]{1,18})")


def declared_bound(x):
    """Only a single explicit line in the original Evidence can enter the pilot."""
    lines = []
    for fence, block, closed in code_blocks(x.parts.get("依据", "")):
        if fence and not closed:
            return None
        if not fence:
            lines.extend(s for s in block if s.startswith("LJ12-6/3D"))
    match = DECLARATION.fullmatch(lines[0]) if len(lines) == 1 else None
    return match[1] if match else None


def number(value):
    return format(Decimal(value), "f").replace("-", "−")


def check_limits(c, sources):
    """One attributed example per partially checked source, not an inference
    about the union of all checks. Omit these once a full check agrees."""
    w = c.w
    for row in sources:
        if w.status(row["id"]) != PARTIAL:
            continue
        checks = sorted(w.valid_replies(row["id"]), key=lambda r: (r.at, r.id), reverse=True)
        for r in checks:
            if not (r.outcome == "scoped" and w.counts(r) and c.current(r.id)):
                continue
            note = r.correction
            limit = tr(note["zh"], note["en"]) if note else r.field("unchecked", r.get("unchecked"))
            if limit:
                yield dict(id=r.id, source=row["id"], method=row["method"], text=limit)
                break


def review(c):
    """Compute a snapshot for all three readers from the same public catalog."""
    if TOPIC not in c.topics:
        return None
    w = c.w
    bounds, ceilings, context, pending = [], [], [], []
    items = c.records(TOPIC)
    for x in reversed(items):
        if not x.claim or x.get("kind") == "未得到结论":
            continue
        xid = x.id
        status = w.status(xid)
        known = xid in BOUNDS or xid in CEILINGS or xid in CONTEXT
        # A reply's object can be an individual result or a question. Neither
        # routine checks nor inherited parent links are new physical bounds.
        if not known and x.get("about") and x.outcome != "replaces" and not w.response_data(x).get("answer"):
            continue
        value = None if known else declared_bound(x)
        if not known and not value and x.at <= READ_THROUGH:
            continue
        row = dict(id=xid, at=x.at, status=word(status))
        if status not in (AGREES, PARTIAL, UNVERIFIED):
            reason = tr("分歧或依据待复查，暂不比较", "Withheld pending review of the result or its evidence")
        elif w.withdrawn_evidence(xid):
            reason = tr("引用的依据已撤回，需审读其影响", "A cited result was withdrawn. Assess its impact")
        elif known:
            if xid in CONTEXT:
                context.append(dict(row, text=tr(*CONTEXT[xid])))
            else:
                target, data = (bounds, BOUNDS) if xid in BOUNDS else (ceilings, CEILINGS)
                value, zh, en = data[xid]
                target.append(dict(row, value=value, method=tr(zh, en)))
            continue
        elif not value:
            reason = tr("请核对结论和适用范围", "Check the claim and its scope")
        elif Decimal(value) >= HCP - Decimal("0.000001"):
            reason = tr("接近或超过 HCP 参考值，请先核对模型与精度", "Near or above the HCP reference. Check model and precision")
        elif status != AGREES:
            reason = tr("新下界声明尚缺整项一致核验", "New bound awaiting a full agreeing check")
        else:
            bounds.append(dict(row, value=value, method=tr("新下界声明", "Declared bound")))
            continue
        pending.append(dict(row, reason=reason))

    if not (bounds or ceilings or context or pending):
        return None
    # Stable order retains all independent evidence for equal values. A later
    # formalisation or a weaker certificate is not a new numerical improvement.
    bounds.sort(key=lambda r: Decimal(r["value"]), reverse=True)
    ceilings.sort(key=lambda r: Decimal(r["value"]))
    groups = []
    for row in bounds:
        v = Decimal(row["value"])
        if not groups or Decimal(groups[-1]["value"]) != v:
            groups.append(dict(value=row["value"], sources=[]))
        groups[-1]["sources"].append(row)
    full = next((r["value"] for r in bounds if w.status(r["id"]) == AGREES), None)
    best = groups[0]["value"] if groups else None
    summary = []
    if best:
        gap = HCP - Decimal(best)
        summary.append(tr(
            f"收录的每原子能量下界最高为 {number(best)}，距六方密堆积（HCP）参考值约差 {gap:.6f}。",
            f"The strongest included lower bound per atom is {number(best)}, about {gap:.6f} below the hexagonal close packing (HCP) reference."))
        if full and Decimal(full) != Decimal(best):
            summary.append(tr(f"其中整项复核一致的最高值为 {number(full)}。",
                              f"The strongest with an agreeing full check is {number(full)}."))
        elif full:
            summary.append(tr("这一数值已有整项一致核验。", "This value has an agreeing full check."))
        else:
            summary.append(tr("所列下界尚无整项一致核验。", "No listed bound has an agreeing full check."))
    change = ""
    if best:
        strongest = groups[0]["sources"]
        earlier = [Decimal(r["value"]) for r in bounds if r["at"] < strongest[0]["at"]]
        if earlier:
            delta = Decimal(best) - max(earlier)
            change = tr(f"相较此前收录的最高值，下界提高了 {delta}。",
                        f"The bound improved by {delta} over the previous high in this selection.")
        if len(strongest) > 1:
            change += tr(f"有 {len(strongest)} 条记录给出同一数值，只计一次提升。",
                         f" {len(strongest)} records report this value. The improvement is counted once.")
    ceiling = ceilings[0]["value"] if ceilings else None
    comparison = ""
    if best and ceiling and Decimal(best) > Decimal(ceiling):
        diff = Decimal(best) - Decimal(ceiling)
        comparison = tr(
            f"若两项成立，最强下界比连续正定两点法的上限至少高 {diff}。单靠这类两点法无法追平该下界。",
            f"If both hold, the strongest bound beats the ceiling for continuous positive-definite two-point methods by at least {diff}. These methods alone cannot match it.")
    if pending:
        next_step = tr("先看待审读的记录，核对假设和适用范围，再决定是否更新比较。",
                       "Check the assumptions and scope of the pending records before revising the comparison.")
    elif best and (not full or Decimal(full) != Decimal(best)):
        next_step = tr("优先补核最高下界的证明，先对照原记录和已有复核的未核部分。",
                       "Check the outstanding parts of the strongest bound against the source and the scope of prior checks.")
    else:
        next_step = tr("比较不同方法的适用条件，寻找能排除更多构型的约束。",
                       "Compare the methods’ assumptions and seek constraints that rule out more configurations.")
    limits = list(check_limits(c, groups[0]["sources"])) if groups else []
    return dict(topic=TOPIC, at=c.updated(TOPIC), best=best, full=full, ceiling=ceiling, limits=limits,
                summary=tr("", " ").join(summary), change=change.strip(), comparison=comparison, bounds=groups,
                ceilings=ceilings, context=context, pending=pending[::-1], next=next_step,
                scope=tr("三维 Lennard-Jones 12–6 势，每个无序对计一次。下界须适用于任意有限个互异点。HCP 参考值约为 −8.611070。综述按已收录证据重算，核验状态针对各自原记录。",
                         "3D Lennard-Jones 12–6, counting each unordered pair once. Bounds must cover every finite set of distinct points. HCP reference ≈ −8.611070. This synthesis recomputes from indexed evidence. Each status applies to its own source."))
