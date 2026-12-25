"""Offline walkthrough of the published Figure 9 records. Read data only."""
from fractions import Fraction

import methods
import replay
from lib import tr, word

ORIGINAL = "transit-figure-9"
REVIEW = "verify-0-transit-tss"
FOLLOW_UP = "transit-tss-two-groups"


def require(ok, detail):
    if not ok:
        raise ValueError(tr(f"凌星示范检查失败，核对 {detail}", f"Transit demo check failed. Check {detail}"))


def tables(w, entry, auto):
    info = methods.inspect(w, entry)
    require(info["method_id"] == ORIGINAL, f"{entry.id} method.ref")
    report = replay.run(info["claim"], info["method"], auto_mutate=auto)
    require(replay.strict_passed(report, auto_mutate=auto), f"replay {entry.id} --strict")
    rows = {row["name"]: row for row in report["cases"] if row["kind"] != "invalid"}
    return rows, dict(id=entry.id, status=word(w.status(entry.id)), cases=len(report["cases"]),
                      detected=report["summary"]["detected"], method_id=info["method_id"],
                      method_sha256=info["method_sha256"])


def table(rows, name):
    require(name in rows, name)
    row = rows[name]
    require(set(row["inputs"]) == {"tn", "fp", "fn", "tp"}, name)
    return row["inputs"], Fraction(row["actual"])


def splits(rows, total):
    size = sum(total.values()) // 2
    positives = total["tp"] + total["fn"]
    means = {}
    for pair in ("near-097", "last-hit", "first-miss", "swap-errors"):
        a, left = table(rows, pair + "-a")
        b, right = table(rows, pair + "-b")
        require(sum(a.values()) == sum(b.values()) == size and
                all(a[k] + b[k] == total[k] for k in total), f"{pair} / TN FP FN TP")
        p = a["fn"] + a["tp"]
        require(p <= positives // 2, pair)
        mean = (left + right) / 2
        # The smaller actual class totals are p (positive) and q (negative).
        q = size - (positives - p)
        lower = 1 - (Fraction(total["fn"], p) + Fraction(total["fp"], q)) / 2
        require(mean > lower if pair == "swap-errors" else mean == lower, pair)
        if pair in ("near-097", "last-hit"):
            require(Fraction("0.965") <= mean < Fraction("0.975"), pair)
        else:
            require(Fraction("0.975") <= mean < Fraction("0.985"), pair)
        means[pair] = dict(p=p, mean=str(mean))

    # The lower bound is strictly increasing in p. The adjacent witnesses
    # bracket 0.975, so no more balanced split can round to 0.97.
    last = means["last-hit"]["p"]
    require(means["first-miss"]["p"] == last + 1 and means["swap-errors"]["p"] == last,
            "last-hit / first-miss / swap-errors")
    return means


def run(w):
    for xid in (ORIGINAL, REVIEW, FOLLOW_UP):
        require(xid in w.entries and not w.entries[xid].hidden, xid)
    original, review, follow = (w.entries[xid] for xid in (ORIGINAL, REVIEW, FOLLOW_UP))
    require(review.get("about") == ORIGINAL and follow.get("from") == ORIGINAL
            and {ORIGINAL, REVIEW} <= set(follow.list("uses")), "about / from / uses")
    first, base = tables(w, original, False)
    second, reuse = tables(w, follow, True)
    require(base["method_sha256"] == reuse["method_sha256"], "method.sha256")
    counts, score = table(first, "figure-9")
    require(counts == dict(tn=149310, fp=463, fn=2475, tp=147752), "Figure 9")
    require(table(second, "pooled") == (counts, score), "pooled")
    accuracy = Fraction(counts["tn"] + counts["tp"], sum(counts.values()))
    return dict(original=base, review=dict(id=review.id, result=word(w.result(review))),
                follow_up=reuse, counts=counts, accuracy=str(accuracy), pooled=str(score),
                splits=splits(second, counts))


def describe(data):
    original, review, follow = data["original"], data["review"], data["follow_up"]
    counts, groups = data["counts"], data["splits"]
    score = float(Fraction(data["pooled"]))
    accuracy = float(Fraction(data["accuracy"]) * 100)

    def checks(row):
        n, m = row["cases"], row["detected"]
        return tr(f"{n} 例通过，检出 {m} 个错误变体", f"{n} cases passed, {m} mutations detected")

    lines = [
        tr("1  凌星探测 · 图 9 合并计算", "1  Transit detection · Pooled Figure 9 counts") + f"  [{ORIGINAL}]",
        "   https://doi.org/10.3390/axioms12040348",
        "   " + "  ".join(f"{k.upper()}={v}" for k, v in counts.items()),
        tr(f"   准确率 {accuracy:.2f}%   TSS {score:.10f} → {score:.2f}   论文报告 0.97",
           f"   Accuracy {accuracy:.2f}%   TSS {score:.10f} → {score:.2f}   Paper reports 0.97"),
        "   " + checks(original), "",
        tr("2  已有复核", "2  Published check") + f"  [{REVIEW}]",
        tr("   与原记录比较", "   Compared with the original record") + f" · {review['result']}",
        tr("   原记录", "   Original record") + f"   [{original['status']}]", "",
        tr("3  复用同一公式 · 两组合成数据", "3  Same method · Two synthetic groups") + f"  [{FOLLOW_UP}]",
        "   " + checks(follow) + f"   [{follow['status']}]",
        tr("   每组 150000 条。p 为两组正例数中的较小值。",
           "   Each group has 150000 curves. p is the smaller positive count."),
    ]
    for name, pair in groups.items():
        lines.append(f"   {name:12} p={pair['p']}   " + tr("平均 TSS", "Mean TSS") +
                     f" {float(Fraction(pair['mean'])):.10f}")
    p = groups["last-hit"]["p"]
    lines += [
        tr(f"   均值舍入到 0.97 时，正例较少的一组最多有 {p} 个正例。",
           f"   For a mean rounding to 0.97, the group with fewer positives has at most {p}."),
        "", tr("通过 · 分组仅作对照。无法据此推断论文的计算过程。复算不改变验证状态。",
               "PASS · Synthetic splits cannot establish how the paper computed TSS. Review status is unchanged."),
        tr("原文、推导与投稿步骤见 docs/transit.zh.md", "Source, derivation and submission steps in docs/transit.md"),
    ]
    return "\n".join(lines)
