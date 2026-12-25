"""Verify the fixed engineering snapshot or restore it into a NEW directory.

No network access, subprocesses or execution of archived content.
"""
import argparse
import gzip
import hashlib
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "problems/engineering/files"
MANIFEST = ARCHIVE / "engineering/source.json"
PIN = "fa2e1e6a924ed31c3c31c4ba8fc779340bf562dc4096ec422c66cdf9cbea3396"
SNAPSHOT = "dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inside(root, name):
    parts = name.split("/")
    require(all(p and not p.startswith(".") and not p.endswith((" ", "."))
                and not re.search(r'[\\:<>"|?*\x00-\x1f]', p) for p in parts), "Unsafe name: " + name)
    path = root.joinpath(*parts)
    require(root.resolve() in path.resolve().parents, "Outside archive: " + name)
    return path


def load():
    raw = MANIFEST.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PIN, "Unexpected archive manifest")
    data = json.loads(raw)
    require(data["revision"] == SNAPSHOT, "Unexpected source revision")
    return data


def piece(root, name):
    p = inside(root, name)
    require(p.is_file() and not p.is_symlink(), "Missing or invalid part: " + name)
    return p.read_bytes()


def reconstruct(root, commits, spec):
    """Interleave contributors' lines in source order, then check the Git blob ID."""
    size = spec["bytes"]
    parts = {user: piece(root, name) for user, name in spec["parts"].items()}
    if len(parts) == 1:
        data = next(iter(parts.values()))
        if spec.get("encoding") == "gzip":
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
                data = stream.read(size + 1)
    else:
        streams = {user: io.BytesIO(raw) for user, raw in parts.items()}
        out = io.BytesIO()
        for sha, count in spec["runs"]:
            owner = commits[sha][0]
            for _ in range(count):
                line = streams[owner].readline()
                require(line, "Incomplete component: " + owner)
                out.write(line)
        require(not any(s.read(1) for s in streams.values()), "Leftover source lines")
        data = out.getvalue()
    verify_blob(data, spec["git"], size)
    return data


def verify_blob(data, oid, size):
    require(len(data) == size, "Size mismatch for " + oid)
    # Git's content identifier, not a signature.
    git_id = hashlib.sha1(b"blob %d\0" % size + data).hexdigest()
    require(git_id == oid, "Source mismatch for " + oid)


def restore(dest=None, include_records=False):
    info = load()
    require(dest is None or not dest.exists(), "Destination must not exist")
    if dest is not None:
        require(ROOT.resolve() not in dest.resolve().parents, "Choose a directory outside the repository")
    selected = {}
    for name, spec in info["files"].items():
        inside(ARCHIVE, name)
        try:
            selected[name] = reconstruct(ARCHIVE, info["commits"], spec)
        except (ValueError, OSError) as exc:
            raise ValueError(f"{name}: {exc}") from exc
    if include_records:
        for name, (kind, oid, size) in info["excluded"].items():
            if kind == "record":
                path = ROOT / "problems/pool/files" / ("legacy-" + oid[:12]) / "original.json"
                if not path.exists():
                    continue  # Four cases migrated in article format.
            elif kind == "figure9":
                path = ROOT / "problems/paper-check/files/transit-figure-9" / (
                    "original.md" if name.endswith("zh.md") else "figure9.json")
            else:
                continue
            inside(ARCHIVE, name)
            data = path.read_bytes()
            verify_blob(data, oid, size)
            selected[name] = data
        require(len(selected) == len(info["files"]) + 434, "Missing records")
    patch = info["proposal"]
    require(hashlib.sha256(piece(ARCHIVE, patch["path"])).hexdigest() == patch["sha256"],
            "PR 654 patch does not match the manifest")
    if dest is not None:
        dest.mkdir()
        for name, data in selected.items():
            p = inside(dest, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("xb") as file:
                file.write(data)
    return len(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New output directory. Omit to verify only.")
    parser.add_argument("--include-records", action="store_true", help="Include 432 unchanged records and 2 transit files")
    args = parser.parse_args()
    print(f"Verified {restore(args.output, args.include_records)} files. PR 654 verified separately, not applied.")
