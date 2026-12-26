"""Private, checkout-local subscriptions. Compare record identities, never timestamps."""
import json
import os
import re
import stat
import tempfile
from pathlib import Path

import lib
from lib import tr, word
from page_parts import plain


_ID = re.compile(r"[a-z0-9][a-z0-9-]{1,90}")
_LOGIN = re.compile(r"@[a-z0-9][a-z0-9-]*")
_KINDS = ("publish", "follow", "cite", "verify", "solve", "replace", "status", "invalidated")


def _target(text):
    target = text.strip() if isinstance(text, str) else ""
    if _LOGIN.fullmatch(target.lower()):
        return target.lower()
    if _ID.fullmatch(target):
        return target
    raise ValueError(tr("请指定记录、问题、课题编号或 @账号。", "Specify a record, question, topic ID or @login."))


def _regular(path):
    # Check every existing component before even creating a missing directory.
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            return False
        if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or (part == path and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1))
                or (part != path and not stat.S_ISDIR(info.st_mode))):
            raise ValueError(tr("关注文件及其目录必须是普通文件和目录，不能使用链接。",
                                "The watch file and its directories must be regular files and directories without links."))
    return True


def _unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def _load(path):
    if not _regular(path):
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
        if (not isinstance(data, dict) or data.keys() != {"version", "following"}
                or type(data["version"]) is not int or data["version"] != 1
                or not isinstance(data["following"], dict)):
            raise ValueError
        for target, snapshot in data["following"].items():
            if (target != _target(target) or not isinstance(snapshot, dict) or not snapshot
                    or (not target.startswith("@") and target not in snapshot)):
                raise ValueError
            for xid, row in snapshot.items():
                if (not _ID.fullmatch(xid) or not isinstance(row, list) or len(row) != 2
                        or row[0] not in _KINDS or not isinstance(row[1], str)
                        or row[1].removesuffix("，依据待复查") not in lib.WORDS):
                    raise ValueError
        return data["following"]
    except (ValueError, RecursionError):
        raise ValueError(tr("本地关注文件损坏或格式不受支持，已保留原文件。",
                            "Invalid or unsupported watch file. The original has been preserved.")) from None


def _save(path, before, after):
    if before == after:
        return
    _regular(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with tmp:
            json.dump(dict(version=1, following=after), tmp, ensure_ascii=False)
            tmp.flush()
            os.fsync(tmp.fileno())
        # Serialize the compare-and-replace step, including the very first save.
        lock = path.with_suffix(".lock")
        try:
            lock.mkdir(mode=0o700)
        except FileExistsError:
            raise ValueError(tr("另一个会话正在保存关注，请稍后重试。", "Another session is saving subscriptions. Try again.")) from None
        try:
            if _load(path) != before:
                raise ValueError(tr("关注文件已变化，请重试。", "The watch file has changed. Please retry."))
            os.replace(tmp.name, path)
        finally:
            lock.rmdir()
    finally:
        Path(tmp.name).unlink(missing_ok=True)


class Watch:
    def __init__(self, a, path=None):
        self.a, self.w = a, a.w
        self.path = Path(path).absolute() if path is not None else lib.ROOT / ".cache/community/following.json"
        self.current = {x.id for x in a.items}

    def _subjects(self, target):
        if target.startswith("@"):
            return {x.id for x in self.a.authored(target[1:])}
        if target in self.a.catalog.topics:
            return {target, *(x.id for x in self.a.catalog.records(target))}
        x = self.w.entries.get(target)
        if x and not x.hidden and not x.get("pool") and not lib.archived(x.problem):
            latest = self.w.latest(target)
            if latest in self.current:
                return {target, latest}
        return set()

    def follow(self, target):
        target = _target(target)
        before = _load(self.path)
        subjects = self._subjects(target)
        if not subjects:
            raise ValueError(tr("找不到可关注的公开记录、课题或账号。", "No public record, topic or account found."))
        if target not in before:
            _save(self.path, before, {**before, target: self._snapshot(target, subjects)})
        return dict(target=target, changed=target not in before)

    def unfollow(self, target):
        target = _target(target)
        before = _load(self.path)
        _save(self.path, before, {t: s for t, s in before.items() if t != target})
        return dict(target=target, changed=target in before)

    def following(self):
        rows = []
        for target in _load(self.path):
            available = bool(self._subjects(target))
            title = ""
            if available:
                title = target[1:] if target.startswith("@") else self.w.entries[self.w.latest(target)].name()
            rows.append(dict(target=target, title=plain(title), available=available))
        return rows

    def _snapshot(self, target, subjects):
        # Only IDs, relation codes and language-independent World statuses go to disk.
        w = self.w
        account = target.startswith("@")
        topic = target in self.a.catalog.topics
        snapshot = {}
        if not account:
            snapshot[target] = ["status", w.status(target)]
        for x in self.a.items:
            if x.id == target:
                continue
            about = x.get("about")
            member = x.id in subjects
            # Use one notification per source. An about record's parent is just its filing location.
            if x.get("result") == "replaces" and (member or about in subjects) and w.latest(about) == x.id:
                kind = "replace"
            elif account and member:
                kind = "publish"
            elif x.id in self.a.responses and (self.a.responses[x.id][0] in subjects or (topic and member)):
                kind = self.a.responses[x.id][1]
            elif not about and (member or x.get("from") in subjects or
                                (not account and not topic and subjects.intersection(w.chain(x.id)[:-1]))):
                kind = "follow"
            elif subjects.intersection(w.deps(x.id)):
                kind = "cite"
            else:
                continue
            snapshot[x.id] = [kind, w.status(x.id)]
        return snapshot

    def updates(self, mark_read=False):
        before = _load(self.path)
        after, rows = {}, []
        for target, seen in before.items():
            subjects = self._subjects(target)
            entry = self.w.entries.get(target)
            if not subjects and not (entry and entry.hidden):
                after[target] = seen
                continue
            now = self._snapshot(target, subjects)
            # A check can lose validity even if another check preserves the same overall status.
            for xid, (kind, _) in seen.items():
                if xid in self.current and xid not in now and kind in ("verify", "solve", "invalidated"):
                    now[xid] = ["invalidated", self.w.status(xid)]
            after[target] = now if subjects else {**seen, **now}
            for xid, (kind, status) in now.items():
                previous = ""
                if xid in seen and seen[xid][0] == kind:
                    if seen[xid][1] == status:
                        continue
                    previous = word(seen[xid][1])
                    kind = "status"
                x = self.w.entries[xid]
                rows.append(dict(target=target, id=xid, kind=kind, title=plain(x.name()),
                                 by="" if x.hidden else plain(x.get("by"), 40), status=word(status), previous=previous))
        if mark_read:
            _save(self.path, before, after)
        return rows
