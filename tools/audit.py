"""Read-only relationship and coverage checks for already published records."""
from collections import Counter
from graphlib import CycleError, TopologicalSorter

from check import check_verification, limited_scope
from lib import SCOPE_CORRECTIONS


def inspect(w):
    """Keep structural failures separate from requests for a human reading."""
    errors, review, excluded = [], [], []
    graph = {k: {} for k in ("from", "uses", "about")}
    reports = Counter()
    for path, reason in w.bad.items():
        errors.append(dict(path=path, problem=reason))
    for path in w.twice:
        errors.append(dict(path=path, problem="duplicate-id"))
    for uid, x in w.entries.items():
        for key, edges in graph.items():
            refs = x.list(key)
            edges[uid] = refs
            if len(set(refs)) != len(refs) or (key != "uses" and len(refs) > 1):
                errors.append(dict(id=uid, field=key, problem="invalid-cardinality"))
            for ref in refs:
                target = w.entries.get(ref)
                if not target:
                    errors.append(dict(id=uid, field=key, target=ref, problem="missing"))
                elif key == "from" and x.problem != target.problem:
                    errors.append(dict(id=uid, field=key, target=ref, problem="different-topic"))
                elif key != "from" and target.at > x.at:
                    errors.append(dict(id=uid, field=key, target=ref, problem="later-target"))
        if x.gone or x.notice:
            continue
        if x.get("result"):
            reports[x.get("result")] += 1
        target = w.entries.get(x.get("about"))
        if bool(x.get("about")) != bool(x.get("result")):
            errors.append(dict(id=uid, problem="unpaired-verdict"))
        if not target or target.gone:
            continue
        if w.response_data(x).get("review_state") == "excluded":
            excluded.append(uid)
        if x.correction or not x.get("coverage"):
            continue
        messages, flags = [], []
        check_verification(x, target, messages.append, flags.append)
        errors.extend(dict(id=uid, problem=reason) for reason in messages)
        if flags:
            review.append(dict(id=uid, field="source"))
        for lang, (title, parts) in x.other.items():
            redid = x.fields.get(lang, {}).get("redid", "")
            if x.get("coverage") == "full" and limited_scope(title, redid, parts or {}, target=target):
                review.append(dict(id=uid, field=lang))
    for key, edges in graph.items():
        try:
            TopologicalSorter(edges).prepare()
        except CycleError as exc:
            errors.append(dict(field=key, problem="cycle", ids=exc.args[1]))
    for uid in SCOPE_CORRECTIONS:
        x = w.entries.get(uid)
        if not x or (not x.gone and not x.correction):
            errors.append(dict(id=uid, problem="unmatched-correction"))
    return dict(records=len(w.entries), relations={k: sum(map(len, g.values())) for k, g in graph.items()},
                reported=dict(reports), errors=errors, review=review, excluded=excluded)
