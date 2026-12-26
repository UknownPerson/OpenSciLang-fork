"""Community views share the same eligibility rules. Only World determines record status."""
import json
from datetime import date, datetime, timezone
from pathlib import Path

from lib import archived, topic_order, tr


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Repeated key in editorial notes: {key}")
        result[key] = value
    return result


def load_notes(folder=Path(__file__).with_name("notes")):
    """Editorial annotations keyed by record ID. Keep prose separate from research data."""
    notes = {}
    for path in sorted(folder.glob("*.json")):
        entries = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        if not isinstance(entries, dict):
            raise ValueError(f"{path.name}: expected a mapping of record IDs")
        for xid, fields in entries.items():
            if xid in notes or not isinstance(fields, dict):
                raise ValueError(f"{path.name}: invalid or repeated ID {xid}")
            keys = fields.keys() - {"sources"}
            sources = fields.get("sources", [])
            if (not {"finding", "next"} <= keys <= {"finding", "case", "next", "limit"}
                    or not isinstance(sources, list) or not all(isinstance(s, str) for s in sources)
                    or xid in sources or len(set(sources)) != len(sources)):
                raise ValueError(f"{path.name}: invalid fields for {xid}")
            for key in keys:
                pair = fields[key]
                if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(s, str) and s.strip() for s in pair):
                    raise ValueError(f"{path.name}: {xid}.{key} needs Chinese and English")
            notes[xid] = fields
    return notes


class Catalog:
    def __init__(self, w, notes=None, today=None):
        self.w = w
        self.today = today or datetime.now(timezone.utc).date().isoformat()
        roots = [e.id for e in w.entries.values() if e.id == e.problem and not e.get("pool")
                 and not archived(e.problem) and not e.hidden]
        self.topics = sorted(roots, key=topic_order)
        self._records = {}
        for topic in self.topics:
            items = [w.entries[i] for i in w.topic_records(topic) if i != topic and self.current(i)]
            self._records[topic] = sorted(items, key=lambda x: (x.at, x.id), reverse=True)

        # Exclude an entire note if a cited source is no longer available in its original version.
        self._topics = {x.id: t for t in self.topics for x in self.records(t)}
        items = [w.entries[i] for i in self._topics]
        ids = set(self._topics)
        data = load_notes() if notes is None else notes
        self.notes = {i: n for i, n in data.items() if i in ids and ids.issuperset(n.get("sources", []))}
        self.cases = [x for x in items if self.is_case(x)]
        self.cases.sort(key=lambda x: "case" not in self.notes.get(x.id, {}))
        # Keep non-paper attempts in their original pool, not in the paper-check topic.
        pool = w.entries.get("pool")
        if pool and not pool.hidden and pool.get("pool"):
            items += [x for x in w.entries.values() if x.problem == "pool" and x.id not in ids
                      and x.get("kind") == "未得到结论" and self.current(x.id)]
        self.attempts = [x for x in items if x.claim and
                         (x.get("kind") == "未得到结论" or "limit" in self.notes.get(x.id, {}))]
        self.attempts.sort(key=lambda x: "limit" not in self.notes.get(x.id, {}))

    def current(self, xid):
        w = self.w
        x = w.entries[xid]
        return not (x.hidden or x.get("pool") or archived(x.problem)) and w.latest(xid) == xid

    def topic(self, x):
        return self._topics.get(x.id, x.problem)

    def records(self, topic):
        return self._records[topic]

    def directions(self, topic, login):
        """Classify possible next steps by the evidence missing from this topic."""
        from lib import UNVERIFIED

        w = self.w
        live = [x for x in self.records(topic) if self.active(x)]
        answers = {q.id: w.pending(q.id) for q in live if not q.claim}
        pending = {s.id for group in answers.values() for s in group}
        for x in live:
            if not x.claim:
                if not answers[x.id]:
                    yield x, "question"
            elif w.shaken_at(x.id) or w.broken_at(x.id):
                yield x, "dispute"
            elif x.id in pending:
                if x.get("by").lower() != login:
                    yield x, "solution"
            elif "case" in self.notes.get(x.id, {}) or (x.gap and not w.children(x.id)):
                yield x, "extend"
            elif (not x.get("about") and x.get("by").lower() != login
                  and w.mark(x.id) == UNVERIFIED):
                cited = any(self.current(u.id) and not w.closed(u.id, self.today) for u in w.users.get(x.id, []))
                yield x, "dependency" if cited else "verify"

    def featured(self):
        """Lead with the first listed topic. The others share the remaining slots in weekly rotation."""
        week = (date.fromisoformat(self.today).toordinal() - 1) // 7
        groups = {}
        for x in self.cases:
            groups.setdefault(self.topic(x), []).append(x)
        topics = [t for t in self.topics if t in groups]
        lead, rest = topics[:1], topics[1:]
        if len(rest) > 2:
            start = week % len(rest)
            rest = sorted((rest[start:] + rest[:start])[:2], key=topic_order)
        for topic in lead + rest:
            group = groups[topic]
            choices = [x for x in group if "case" in self.notes.get(x.id, {})] or group
            yield choices[week % len(choices)]

    def active(self, x):
        return not self.w.closed(x.id, self.today) and (x.claim or self.w.mark(x.id) != "已解决")

    def is_case(self, x):
        if not self.active(x):
            return False
        return ("case" in self.notes.get(x.id, {}) or (not x.claim and x.get("call") == "yes")
                or bool(self.w.shaken_at(x.id) or self.w.broken_at(x.id)))

    def text(self, x, key):
        """Get an editor's wording or a factual fallback in the selected language."""
        if key == "next" and not self.active(x):
            return tr("已结束，请查阅原记录的后续进展。", "Closed. See the record for follow-up work.")
        pair = self.notes.get(x.id, {}).get(key)
        if pair:
            return tr(*pair)
        if key in ("case", "finding"):
            return x.name()
        if key == "limit":
            if x.get("moved_by") and "draft.limitations" in x.parts.get("不确定之处", ""):
                return tr("原作者在附件的 draft.limitations 中列出限制，搬入时未独立复核。",
                          "See draft.limitations in the original attachment. Import did not verify the result.")
            return x.sections().get("不确定之处") or tr("原记录未得到结论。", "The record reports no conclusion.")
        if self.w.shaken_at(x.id):
            return tr("重新检查受影响的依据，说明结论是否仍成立。",
                      "Recheck the affected evidence. Does the conclusion still hold?")
        if self.w.broken_at(x.id):
            return tr("对照原记录与复核，找出第一处影响结论的差异。",
                      "Compare the record and its verification. Where do the results first diverge?")
        return x.sections().get("待解决") or tr("检查已有方法的限制，说明继续研究还需要什么。",
                                             "Check the limits of the method and identify what would let you proceed.")
