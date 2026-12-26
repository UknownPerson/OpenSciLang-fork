"""Current public work and direct contributions across accounts. No local user state."""
from typing import NamedTuple

from lib import Entry, tr


class Edge(NamedTuple):
    source: Entry
    target: Entry
    kinds: tuple


def relation(kind):
    return tr(*{"follow": ("接续", "follow-up"), "cite": ("引用", "citation"),
                "verify": ("验证", "verification"), "solve": ("提交解答", "proposed answer")}[kind])


class Activity:
    def __init__(self, catalog):
        self.catalog, self.w = catalog, catalog.w
        items = (x for x in self.w.entries.values() if x.id != x.problem and catalog.current(x.id))
        self.items = sorted(items, key=lambda x: (x.at, x.id), reverse=True)
        self.responses = {}
        for target in self.items:
            if target.claim:
                for check in self.w.valid_replies(target.id):
                    self.responses[check.id] = (target.id, "verify")
            else:
                # The solution itself can be revised. Keep the question as its target.
                for solution in self.w.solutions(target.id):
                    self.responses[solution.id] = (target.id, "solve")
        self.edges = list(self._edges())

    def authored(self, login):
        return [x for x in self.items if x.get("by").casefold() == login.casefold()]

    def _edges(self):
        current = {x.id: x for x in self.items}
        for x in self.items:
            # A verification inherits a parent for placement. It does not extend that parent.
            targets = {}
            if x.id in self.responses:
                target, kind = self.responses[x.id]
                targets[target] = [kind]
            elif not x.get("about"):
                targets[x.get("from")] = ["follow"]
            for ref in dict.fromkeys(self.w.deps(x.id)):
                targets.setdefault(ref, []).append("cite")
            for xid, kinds in targets.items():
                old = current.get(xid)
                if old and old.get("by") and x.get("by") and old.get("by").casefold() != x.get("by").casefold():
                    yield Edge(x, old, tuple(kinds))
