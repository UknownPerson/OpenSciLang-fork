"""Maintenance checks for the OpenSciLang Journal. Read only: it never edits, commits or publishes.

  maintain.py status [--live] [--json]   list maintenance tasks for the Journal
  maintain.py check [--browser] [--shots DIR]   build both editions and check them before review

See docs/site/MAINTAIN.md for the procedures that follow from each task.
"""

import argparse
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import urllib.request
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SITE = ROOT / "docs/site"
JS = SITE / "journal/journal.js"
PHOTO = SITE / "art/photo"
LIVE = "https://ai-native-research.github.io/OpenSciLang/research.json"
MAX_KB = 300
MIN_WIDTH = 1200
# Include the builder and the configuration used by lib.world() for visibility and verification.
INPUTS = ["problems", "docs/site/journal", "docs/site/art/photo", "docs/start.zh.md", "docs/site/tools/journal.py",
          "tools/lib.py", "tools/verification_scopes.json", "community.json", "moderation.json", "LICENSE", "NOTICE"]
WIDTHS = (375, 768, 1280)
BAD = ("undefined", "NaN", "[object Object]")

sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(SITE / "tools"))
import lib  # noqa: E402
from lib import tr  # noqa: E402


def table(js, name):
    """Read a flat object literal such as `const fields = {...};` from journal.js."""
    m = re.search(r"const %s = \{(.*?)\n  \};" % name, js, re.S)
    if not m:
        return None
    return dict(re.findall(r"^\s*'?([\w-]+)'?:\s*'([^']*)',?$", m[1], re.M))


def page_facts(js):
    """Everything in journal.js that a maintainer edits by hand."""
    diagram = js[js.find("function diagram"):js.find("function cover")]
    return dict(
        fields=table(js, "fields"),
        short=table(js, "short"),
        ids=dict(re.findall(r"\b(\w+ID) = '([^']+)'", js)),
        aliases=dict(re.findall(r"topic === '([\w-]+)' \? '([\w-]+)'", js)),
        schematic=re.findall(r"if \(topic === '([\w-]+)'\)", diagram),
    )


def webp_size(path):
    """Check the RIFF container and frame headers. The browser checks actual decoding."""
    b = path.read_bytes()
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP" or int.from_bytes(b[4:8], "little") + 8 != len(b):
        return None
    pos, canvas, frame = 12, None, None
    while pos < len(b):
        if pos + 8 > len(b):
            return None
        kind = b[pos:pos + 4]
        length = int.from_bytes(b[pos + 4:pos + 8], "little")
        start = pos + 8
        pos = start + length + (length % 2)  # RIFF chunks are padded to even lengths.
        if pos > len(b):
            return None
        header = b[start:start + min(length, 10)]
        if kind == b"VP8X":
            if start != 20 or length != 10:
                return None
            canvas = (int.from_bytes(header[4:7], "little") + 1, int.from_bytes(header[7:10], "little") + 1)
        elif kind == b"VP8 ":
            if length <= 10 or header[3:6] != b"\x9d\x01\x2a":
                return None
            frame = (int.from_bytes(header[6:8], "little") & 0x3FFF, int.from_bytes(header[8:10], "little") & 0x3FFF)
        elif kind == b"VP8L":
            if length <= 5 or header[0] != 0x2F:
                return None
            v = int.from_bytes(header[1:5], "little")
            frame = ((v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1)
        elif kind == b"ANMF" and canvas and length > 24:
            frame = canvas
    if not frame or 0 in frame or (canvas and canvas != frame):
        return None
    return frame


def topics_of(items, fields):
    """Same rule as journal.js: listed or used topics whose root record is visible, except the pool."""
    ids = {r["id"] for r in items}
    seen = list(fields or {}) + [r["problem"] for r in items]
    return [t for t in dict.fromkeys(seen) if t in ids and t != "pool"]


def records(root):
    import journal  # noqa: E402  (imported late: it reads the repository on use, not on import)
    return list(journal.records(root))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def task(out, group, kind, target, text, fix):
    out.append(dict(group=group, kind=kind, target=target, text=text, fix=fix))


def named_records(ids, by):
    """Use the same reference checks for status and the built edition."""
    out, world = [], None
    for key, rid in sorted(ids.items()):
        target = f"{key}={rid}"
        if rid not in by:
            task(out, "C", "missing-id", target, tr("页面引用的记录已不公开", "Referenced record is not public"),
                 tr("换成仍然公开的记录，并检查相关文案", "Point to a visible record and check the copy"))
        elif by[rid]["status"] == "已有更新版本":
            # Superseded entries remain visible. Resolve the whole chain, including withdrawn successors.
            if world is None:
                world = lib.world(ROOT)
            latest = world.latest(rid)
            message = tr(f"已有更新版本 {latest}", f"Superseded by {latest}")
            if latest not in by:
                message += tr("（新版不公开）", " (new version not public)")
            task(out, "C", "superseded-id", target, message,
                 tr("选择当前公开版本，并检查相关文案", "Choose a current public record and check the copy"))
        else:
            task(out, "C", "featured", target, lib.word(by[rid]["status"]),
                 tr("状态变化时检查首页和实验页的文案", "Check the home and lab copy when the status changes"))
    return out


def status(live=False, items=None, js=None):
    js = JS.read_text(encoding="utf-8") if js is None else js
    items = records(ROOT) if items is None else items
    f = page_facts(js)
    out = []
    if f["fields"] is None or f["short"] is None:
        task(out, "B", "unreadable", "journal.js", tr("读不出 fields 或 short 表", "Cannot read the fields or short table"),
             tr("journal.js 的结构变了，先更新 maintain.py 的 table()", "journal.js changed; update table() in maintain.py first"))
        return out
    by = {r["id"]: r for r in items}
    covers = {p.stem: p for p in PHOTO.glob("*.webp")}
    topics = topics_of(items, f["fields"])
    # B. Topics: labels, short questions and covers.
    for t in topics:
        if t not in f["fields"]:
            task(out, "B", "no-field", t, tr("缺学科标签", "No subject label"),
                 tr("在 journal.js 的 fields 里加一项", "Add an entry to fields in journal.js"))
        if t not in f["short"]:
            task(out, "B", "no-short", t, tr("缺短问题，卡片显示的是完整标题：", "No short question; the card shows the full title: ") + by[t]["title"],
                 tr("在 short 里加一句不超过 20 字的问题", "Add a question of up to 20 characters to short"))
        image = f["aliases"].get(t, t)
        if image not in covers:
            what = tr("示意图", "a schematic") if t in f["schematic"] else tr("通用示意图", "the generic schematic")
            task(out, "B", "no-cover", t, tr("没有封面，目前显示", "No cover; the page shows ") + what,
                 tr("按流程 B 出图，放到 art/photo/", "Make a cover with procedure B and add it to art/photo/") + f"{t}.webp")
        elif image != t:
            task(out, "B", "borrowed-cover", t, tr("借用了 ", "Borrows the cover of ") + image + tr(" 的封面", ""),
                 tr("出一张专属封面，再删掉 cover() 里的映射", "Make its own cover, then remove the mapping in cover()"))
    for t in f["schematic"]:
        if t in covers:
            task(out, "B", "stale-schematic", t, tr("已有封面，diagram() 里的示意图不会再显示", "Has a cover, so its schematic in diagram() is no longer shown"),
                 tr("删掉该分支，并更新关于页“…封面是示意图”的说明", "Remove the branch and update the about-page note on schematic covers"))
    # The pool has a detail page even though it is absent from the topic grid.
    visible = set(topics) | ({"pool"} & by.keys())
    used = {f["aliases"].get(t, t) for t in visible}
    for name, path in sorted(covers.items()):
        if name not in used:
            task(out, "F", "unused-cover", name, tr("封面没有对应的课题", "Cover has no matching topic"),
                 tr("确认课题是否已归档，再决定删除", "Check whether the topic was archived before deleting"))
        size = webp_size(path)
        kb = path.stat().st_size / 1024
        if size is None:
            task(out, "B", "bad-cover", name, tr("不是有效的 WebP", "Not a valid WebP file"), tr("重新导出", "Export it again"))
        else:
            w, h = size
            if kb > MAX_KB or w < MIN_WIDTH or abs(w / h - 1.5) > 0.02:
                task(out, "B", "cover-spec", name, f"{w}×{h}, {kb:.0f} KB",
                     tr(f"导出为 1200×800、不超过 {MAX_KB} KB 的 WebP", f"Export as a 1200×800 WebP of at most {MAX_KB} KB"))
    # C. Records named in the page code.
    out.extend(named_records(f["ids"], by))
    # A. Published edition.
    if live:
        try:
            with urllib.request.urlopen(LIVE, timeout=20) as r:
                sha = json.load(r)["sha"]
                if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
                    raise ValueError(tr("线上版本号无效", "Invalid published commit ID"))
        except Exception as e:  # noqa: BLE001  (report any network failure as a task)
            task(out, "A", "live-unknown", LIVE, tr("读取线上版本失败：", "Could not read the published edition: ") + str(e), "")
        else:
            behind = git("rev-list", "--count", f"{sha}..HEAD", "--", *INPUTS) if git("cat-file", "-t", sha) else ""
            if behind == "":
                task(out, "A", "live-unknown", sha[:10], tr("本地没有线上版本对应的提交，先 git fetch", "The published commit is not in this clone; run git fetch"), "")
            elif behind != "0":
                task(out, "A", "live-behind", sha[:10], tr(f"线上版本之后有 {behind} 个提交改了 Journal 的输入", f"{behind} commits since the published edition change its inputs"),
                     tr("先检查自动部署，失败时请维护者补发 journal.yml", "Check the automatic deployment. If it failed, ask a maintainer to rerun journal.yml"))
    return out


def print_status(out):
    if not out:
        print(tr("没有待办。", "Nothing to do."))
    for g in "ABCF":
        rows = [x for x in out if x["group"] == g]
        if rows:
            print(f"\n[{g}]")
        for x in rows:
            print(f"  {x['target']}: {x['text']}" + (f"\n      → {x['fix']}" if x["fix"] else ""))


def chrome():
    for name in ("chrome", "google-chrome", "chromium", "chromium-browser", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.environ.get(key):
            for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                path = Path(os.environ[key]) / app
                if path.is_file():
                    return str(path)
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.isfile(mac):
        return mac
    return None


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        # Keep the probe's load event pending until all bitmap decodes settle.
        # Chrome can otherwise dump the DOM before the last images are decoded.
        if self.path == "/cover-check-wait":
            self.server.decoded.wait(timeout=20)
        elif self.path == "/cover-check-done":
            self.server.decoded.set()
        else:
            return super().do_GET()
        self.send_response(204)
        self.end_headers()


@contextmanager
def serve(folder):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: Quiet(*a, directory=str(folder)))
    httpd.decoded = threading.Event()
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()
        httpd.server_close()


def page_errors(route, dom):
    """Check the rendered route, excluding the navigation, footer and dialogs."""
    match = re.search(r"<main\b[^>]*>(.*?)</main>", dom, re.S)
    body = match[1] if match else ""
    markers = {"map": 'id="starInfo"', "tasks": 'id="work"', "ai": 'id="instruction"',
               "reviews": 'id="reviewRows"', "community": 'id="contrib"', "person": 'id="profileMain"',
               "home": "<canvas", "topics": 'href="#topic/pool"', "library": 'id="items"',
               "lab": 'id="experiment"', "about": "<h2>", "topic": 'id="topicBody"'}
    # Loading placeholders and unavailable() have text, but no route-specific content.
    if not re.search(r"<h1\b[^>]*>.+?</h1>", body, re.S) or markers[route.split("/")[0]] not in body:
        return [f"#{route}: " + tr("正文为空或页面未加载成功", "empty or failed to load")]
    text = html.unescape(re.sub(r"<script.*?</script>|<[^>]+>", " ", body, flags=re.S))
    return [f"#{route}: " + tr("出现 ", "contains ") + word for word in BAD
            if re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", text)]


def cover_errors(site, base, flags):
    """Ask the browser to decode every cover, including those below the fold."""
    covers = sorted((site / "art").glob("*.webp"))
    if not covers:
        return []
    # The probe exists only in the temporary build, separate from both shipped editions.
    probe = site / "check-covers.html"
    images = "".join(f'<img data-src="art/{urllib.parse.quote(p.name)}">' for p in covers)
    probe.write_text('<!doctype html><meta charset="utf-8"><body>' + images + """
        <iframe hidden src="/cover-check-wait"></iframe>
        <script>
        Promise.allSettled(Array.from(document.images, async (img, i) => {
          const response = await fetch(img.dataset.src);
          if (!response.ok) return;
          const bitmap = await createImageBitmap(await response.blob());
          if (bitmap.width && bitmap.height) img.dataset.decoded = i;
          bitmap.close();
        })).then(() => fetch('/cover-check-done'));
        </script>""", encoding="utf-8")
    result = subprocess.run(flags + ["--dump-dom", f"{base}/{probe.name}"], capture_output=True,
                            text=True, encoding="utf-8", timeout=90)
    if result.returncode:
        return [tr("浏览器检查封面失败", "Browser cover check failed")]
    decoded = set(re.findall(r'data-decoded="(\d+)"', result.stdout))
    return [f"art/{p.name}: " + tr("浏览器无法解码", "browser could not decode image")
            for i, p in enumerate(covers) if str(i) not in decoded]


def screenshot(site, origin, flags, route, width, path):
    # Desktop Chrome can lay out a 375 px screenshot at 500 px and crop the right
    # edge. A fixed-width frame gives the page the intended CSS viewport.
    frame = site / f"preview-{route}-{width}.html"
    frame.write_text('<!doctype html><style>body{margin:0}iframe{display:block;border:0}</style>'
                     f'<iframe width="{width}" height="2400" src="index.html#{route}"></iframe>', encoding="utf-8")
    with tempfile.TemporaryDirectory() as folder:
        shot = Path(folder) / "shot.png"
        result = subprocess.run(flags + ["--hide-scrollbars", "--force-device-scale-factor=1",
                                         f"--window-size={width},2400", f"--screenshot={shot}", f"{origin}/{frame.name}"],
                                capture_output=True, timeout=90)
        if result.returncode or not shot.is_file():
            return False
        with shot.open("rb") as f:
            header = f.read(24)
        if not header.startswith(b"\x89PNG\r\n\x1a\n") or int.from_bytes(header[16:20], "big") != width:
            return False
        shutil.copyfile(shot, path)
        return True


def browser_check(site, topics, shots):
    exe = chrome()
    if not exe:
        return [tr("没有找到 Chrome 或 Edge，跳过浏览器检查", "Chrome or Edge not found; browser check skipped")], []
    errors, notes = [], []
    with serve(site) as origin, tempfile.TemporaryDirectory() as profile:
        base = f"{origin}/index.html"
        flags = [exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}"]
        errors.extend(cover_errors(site, origin, flags))
        flags.append("--virtual-time-budget=8000")
        labs = ["lab/" + name for name in ("wind", "math", "ice", "oracle", "transit")]
        routes = ["home", "topics", "library", "lab", "about", "tasks", "ai", "reviews", "community", "map"]
        index = json.loads((site / "research.json").read_text(encoding="utf-8"))
        author = next((r["by_id"] for r in index["records"] if r.get("by_id")), None)
        if author:
            routes.append(f"person/{author}")
        for route in routes + labs + [f"topic/{t}" for t in topics]:
            result = subprocess.run(flags + ["--dump-dom", f"{base}#{route}"], capture_output=True,
                                    text=True, encoding="utf-8", timeout=90)
            if result.returncode:
                errors.append(f"#{route}: " + tr("浏览器运行失败", "browser exited with an error"))
            else:
                errors.extend(page_errors(route, result.stdout))
        if shots:
            shots.mkdir(parents=True, exist_ok=True)
            for w in WIDTHS:
                for route in ("home", "topics", "lab"):
                    path = (shots / f"{route}-{w}.png").resolve()
                    if screenshot(site, origin, flags, route, w, path):
                        notes.append(str(path))
                    else:
                        errors.append(f"{path}: " + tr("截图失败或宽度错误", "screenshot failed or has the wrong width"))
    return errors, notes


def check(browser=False, shots=None):
    errors, notes = [], []
    if shutil.which("node"):
        for script in sorted(JS.parent.glob("*.js")):
            r = subprocess.run(["node", "--check", str(script)], capture_output=True, text=True)
            if r.returncode:
                errors.append(script.name + ": " + r.stderr.strip())
    with tempfile.TemporaryDirectory() as folder:
        r = subprocess.run([sys.executable, str(SITE / "tools/journal.py"), "--output", folder], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            return [tr("构建失败：", "Build failed: ") + r.stderr.strip()[-2000:]], notes
        notes.append(r.stdout.strip())
        site = Path(folder) / "site"
        data = json.loads((site / "research.json").read_text(encoding="utf-8"))
        js = (site / "journal.js").read_text(encoding="utf-8")
        f = page_facts(js)
        topics = topics_of(data["records"], f["fields"])
        by = {r["id"]: r for r in data["records"]}
        for item in named_records(f["ids"], by):
            if item["kind"] != "featured":
                errors.append(f"{item['target']}: {item['text']}")
        for t in topics:
            if (f["aliases"].get(t, t) not in data["covers"]) and t not in f["schematic"]:
                notes.append(f"{t}: " + tr("没有封面，显示通用示意图", "no cover; the generic schematic is shown"))
        for name in data["covers"]:
            size = webp_size(site / "art" / f"{name}.webp")
            if size is None:
                errors.append(f"art/{name}.webp: " + tr("不是有效的 WebP", "not a valid WebP file"))
            elif (site / "art" / f"{name}.webp").stat().st_size > MAX_KB * 1024:
                errors.append(f"art/{name}.webp: " + tr(f"超过 {MAX_KB} KB", f"larger than {MAX_KB} KB"))
        notes.append(tr(f"首屏数据 research.json {len(json.dumps(data, ensure_ascii=False).encode()) // 1024} KB，",
                        f"research.json {len(json.dumps(data, ensure_ascii=False).encode()) // 1024} KB, ")
                     + tr(f"{len(topics)} 个课题，{len(data['covers'])} 张封面", f"{len(topics)} topics, {len(data['covers'])} covers"))
        if browser:
            e, n = browser_check(site, topics, shots)
            errors += e
            notes += n
    return errors, notes


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", choices=["zh", "en"], default="zh")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("--live", action="store_true", help="compare with the published edition (network)")
    s.add_argument("--json", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("--browser", action="store_true", help="open the built pages in headless Chrome or Edge")
    c.add_argument("--shots", type=Path, help="save screenshots at 375, 768 and 1280 px here")
    a = p.parse_args()
    lib.use(a.lang)
    if a.cmd == "status":
        out = status(a.live)
        print(json.dumps(out, ensure_ascii=False, indent=1)) if a.json else print_status(out)
        return 0
    errors, notes = check(a.browser or bool(a.shots), a.shots)
    for n in notes:
        print(n)
    for e in errors:
        print("ERROR", e)
    print(tr(f"{len(errors)} 个错误", f"{len(errors)} errors"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
