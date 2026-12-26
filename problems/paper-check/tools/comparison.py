"""Descriptive counts for one complete blind reading. 单次盲读的描述统计。"""


def _labels(answers, field):
    groups, unclassified = {}, []
    for row in answers:
        label = row.get(field, "").strip()
        if label:
            groups.setdefault(label, []).append(row["reader"])
        else:
            unclassified.append(row["reader"])
    return dict(classified=len(answers) - len(unclassified), unclassified=unclassified,
                groups=list(groups.values()))


def compare(replies):
    """Return JSON data without any free text or labels. 不披露原文或手填标签。

    total and outcomes count all readers, overall and by outcome. Only answered
    replies contribute observations below. 总人数和各状态人数涵盖全体读者，
    以下各项仅采纳实质答卷。

    conclusions and methods each give a classified count, unclassified reader
    IDs and groups of IDs sharing a trimmed, case-sensitive label. 结论和方法
    各列已分类人数、未分类读者及同标签读者组。仅去除标签首尾空白，组大小即人数。

    conclusions.majority lists at least two readers exceeding half of total.
    Only then does minority list all other classified readers. unanimous means
    everyone belongs to the majority. 多数须至少两人且超过全体半数。有多数时，
    其余已分类读者为少数。无多数时两列均为空。全体均在多数组才算一致。

    duplicate_texts groups readers with equal whitespace-normalized text.
    Counts retain duplicates. Check independence manually. 合并空白后正文相同
    的读者列为一组。保留原计数，独立性需人工核实。

    minutes includes all readers, even failed attempts. 耗时涵盖所有读者，
    含失败和无法访问者。列出已报和未报人数。无人填报时总和为空。

    Labels and times are self-reported. Neither agreement nor coverage measures
    accuracy or method effectiveness. 自报分组和耗时不能判定对错或方法优劣。
    """
    total = len(replies)
    if not total:
        raise ValueError("需要至少一份回复 / Expected at least one reply")
    outcomes = dict.fromkeys(("answered", "inconclusive", "unavailable", "error"), 0)
    readers, answers = set(), []
    for row in replies:
        reader, outcome = row["reader"], row["outcome"]
        if not (isinstance(reader, str) and len(reader) == 1 and "A" <= reader <= "Z") or reader in readers:
            raise ValueError("读者须为不重复的大写字母 / Expected distinct reader IDs A-Z")
        readers.add(reader)
        if outcome not in outcomes:
            raise ValueError("未知回复状态 / Unknown outcome")
        outcomes[outcome] += 1
        if outcome == "answered":
            answers.append(row)

    answers.sort(key=lambda row: row["reader"])
    conclusions = _labels(answers, "conclusion")
    groups = conclusions["groups"]
    majority = next((g for g in groups if len(g) >= 2 and 2 * len(g) > total), [])
    minority = sorted(r for g in groups if g != majority for r in g) if majority else []
    conclusions.update(majority=majority, minority=minority, unanimous=len(majority) == total)

    texts, minutes = {}, []
    for row in answers:
        text = " ".join(row["text"].split())
        texts.setdefault(text, []).append(row["reader"])
    for row in replies:
        value = row.get("minutes")
        if value is not None:
            if type(value) is not int or value <= 0:
                raise ValueError("分钟数须为正整数 / Expected positive integer minutes")
            minutes.append(value)

    return dict(total=total, outcomes=outcomes, conclusions=conclusions, methods=_labels(answers, "method"),
                duplicate_texts=[group for group in texts.values() if len(group) > 1],
                minutes=dict(reported=len(minutes), missing=total - len(minutes),
                             total=sum(minutes) if minutes else None))
