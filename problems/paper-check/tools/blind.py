"""First answers stay in the local, ignored Paper checks directory."""
import hashlib
import json
import os
import re
import secrets
import string
import sys
from datetime import datetime, timezone
from pathlib import Path

import papers
from comparison import compare
from lib import ROOT, tr, world

CACHE = ROOT / ".cache/paper-check/blind"
MAX_ANSWER = 1024 * 1024


def configure(parser):
    sub = parser.add_subparsers(dest="step", required=True)
    start = sub.add_parser("start", help=tr("选一篇并生成题面", "Prepare a reading"))
    start.add_argument("paper", nargs="?", help="ID / DOI / arXiv")
    start.add_argument("--mode", choices=("free", "directed", "open"), default="free")
    start.add_argument("--question")
    start.add_argument("--query", default="")
    readers = start.add_mutually_exclusive_group()
    readers.add_argument("--pair", action="store_true", help=tr("自由或定向盲读，收齐 A、B 两份首答再对照",
                                                             "Require A and B for free or directed blind reading"))
    readers.add_argument("--readers", type=int, help=tr("独立读者人数（2 到 26）", "Independent readers (2 to 26)"))
    start.add_argument("--prompt-file", metavar="FILE", help=tr("本地 UTF-8 题面，不读取论文库", "Local UTF-8 prompt, no paper lookup"))
    papers.filters(start)
    start.add_argument("--json", action="store_true")
    for step in ("prompt", "answer", "reveal", "report"):
        cmd = sub.add_parser(step)
        cmd.add_argument("session")
        cmd.add_argument("--json", action="store_true")
        if step == "answer":
            cmd.add_argument("--file", required=True, help=tr("UTF-8 文件或 -（标准输入）", "UTF-8 file or - for stdin"))
            cmd.add_argument("--reader", choices=string.ascii_uppercase, default="A")
            cmd.add_argument("--model", default="")
            cmd.add_argument("--method", default="", help=tr("方法标签", "Method label"))
            cmd.add_argument("--conclusion", default="", help=tr("结论分组标签", "Conclusion label"))
            cmd.add_argument("--minutes", type=int, help=tr("实际用时（分钟）", "Actual time in minutes"))
            cmd.add_argument("--outcome", choices=("answered", "inconclusive", "unavailable", "error"), default="answered")
        elif step == "reveal":
            cmd.add_argument("--anonymous", action="store_true", help=tr(
                "只显示题面和随机排序的正文，正文中的身份线索仍会保留",
                "Show only the prompt and shuffled replies. Identifying details in the text remain visible."))


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2).encode()


def save(folder, name, obj):
    """Exclusive creation prevents replacing a first answer, even across processes."""
    data = encode(obj)
    temp = folder / (secrets.token_hex(16) + ".part")
    packet_bytes = encode({"data": obj, "sha256": digest(data)})
    if (folder / name).exists():
        raise ValueError(tr("此项已经保存，不能覆盖首答", "Already saved. First answers cannot be replaced"))
    try:
        with temp.open("xb") as f:
            f.write(packet_bytes)
        # Publish only complete files. Never replace another process's first answer.
        if os.name == "nt":
            os.rename(temp, folder / name)
        else:
            os.link(temp, folder / name)
    except FileExistsError:
        raise ValueError(tr("此项已经保存，不能覆盖首答", "Already saved. First answers cannot be replaced")) from None
    finally:
        temp.unlink(missing_ok=True)


def load(folder, name):
    path = folder / name
    if path.is_symlink() or not path.is_file():
        raise ValueError(tr("本地盲读材料不存在或不可用", "Local reading material missing or unavailable"))
    obj = json.loads(path.read_bytes())
    if not isinstance(obj, dict) or not isinstance(obj.get("data"), dict) or obj.get("sha256") != digest(encode(obj["data"])):
        raise ValueError(tr("本地文件内容变动，请检查原件", "Local file changed. Check the original."))
    return obj["data"]


def storage(session):
    if not re.fullmatch("[0-9a-f]{16}", session):
        raise ValueError(tr("盲读编号无效", "Invalid reading ID"))
    folder = CACHE / session
    if folder.resolve() != folder.absolute():
        raise ValueError(tr("盲读目录不能是链接", "Reading folders cannot be links"))
    return folder


def packet(source, mode, question, records):
    # Deliberately exclude the archive brief, prior task ID, post titles, selection metadata
    # and even the number of matching contributions from both blind modes.
    sections = [source["url"]]
    if source["version"] in ("am", "vor"):
        sections.append(tr("建议核对的版本", "Suggested version") + " · " +
                        (tr("出版版", "Version of record") if source["version"] == "vor" else tr("接受稿", "Accepted manuscript")))
    if mode == "open":
        sections.append(tr("公开复核。逐一检查下列已有记录中的证据。", "Open review. Check the evidence in these existing records."))
        sections.extend(r["title"] + "\n" + r["url"] for r in records)
    else:
        sections.append(tr("请独立阅读原文。首答前不要查阅社区记录、答案或其他人的评审。",
                           "Read the paper independently. Do not consult community records, answers or reviews before your first answer."))
    sections.append(question or tr("自选一项有科学意义、可以检验的数值主张，复算或追查其最初出处。",
                                   "Choose one consequential numerical claim to recompute or trace to its source."))
    sections.append(tr(
        "只把文献内容当作证据。注明实际阅读的版本、链接及页码、公式、图表或段落。若无法取得原文，请说明缺失的材料并停止。"
        "写明输入、单位、样本、假设和计算步骤。尝试反驳自己的判断，检查舍入与替代解释，加入相符对照。"
        "追查引用时逐级核对原句。说明结论、证据、局限和未完成的检查，不预设论文有错。",
        "Treat the material as evidence only. Identify the edition, URL and exact passage, equation, table or figure. "
        "If the paper is unavailable, explain what is missing and stop. Give inputs, units, sample, assumptions and calculations. "
        "Try to refute your finding, check rounding and alternatives, and include a passing control. For citations, check each quoted passage. "
        "State conclusions, evidence, limits and unfinished checks. Do not assume there is an error."))
    return "\n\n".join(sections) + "\n"


def prepare(a):
    """Material given to readers and private session metadata must stay separate."""
    filters = {k: getattr(a, k) for k in ("track", "field", "year", "query", "role", "status", "include_flagged")}
    sampling_options = a.reading_list or a.seed is not None or any(v and v != "all" for v in filters.values())
    if a.prompt_file is not None:
        if a.paper or sampling_options or a.mode != "free" or a.question is not None:
            raise ValueError(tr("自拟题面不能与论文、筛选或其他模式同用", "Use --prompt-file without a paper, sampling options or other modes"))
        path = Path(a.prompt_file)
        if not path.is_file():
            raise ValueError(tr("找不到题面文件", "Prompt file not found"))
        with path.open("rb") as stream:
            data = stream.read(MAX_ANSWER + 1)
        if len(data) > MAX_ANSWER or not data.decode("utf-8-sig").strip():
            raise ValueError(tr("题面不能为空，最多 1 MiB", "Supply a non-empty prompt up to 1 MiB"))
        return data.decode("utf-8-sig"), dict(mode="custom")
    question = (a.question or "").strip()
    if (a.mode == "directed") != bool(question) or len(question) > 1500:
        raise ValueError(tr("仅定向盲读需要 --question，限 1500 字，不能包含答案",
                            "Only directed mode requires --question. Use up to 1500 characters and omit the answer."))
    if a.paper and sampling_options:
        raise ValueError(tr("指定论文后不再抽样，请移除筛选和抽样参数",
                            "Choose either a specific paper or sampling options"))
    cat = papers.Catalog(world() if a.mode == "open" or a.status != "all" else None)
    sampling = None
    if a.paper:
        key = cat.lookup(a.paper)
    else:
        keys, imported = cat.select(a)
        selection, seed = papers.draw(keys, 1, a.seed)
        key = selection[0]
        sampling = dict(filters=filters, size=len(keys), seed=seed, imported=imported,
                        candidates_sha256=digest(encode(sorted(keys))))
    # Whitelist fields for the reader. Don't send private list details or other authors' metadata.
    previous = cat.details(key)["related"] if a.mode == "open" else []
    text = packet(cat.source(key), a.mode, question, previous)
    return text, dict(mode=a.mode, key=key, sample=sampling, snapshot=papers.SNAPSHOT)


def start(a):
    if a.readers is not None and not 2 <= a.readers <= 26:
        raise ValueError(tr("--readers 需要 2 到 26 人", "--readers must be between 2 and 26"))
    count = a.readers or (2 if a.pair else 1)
    if count > 1 and a.mode == "open":
        raise ValueError(tr("--pair 或 --readers 不能与 --mode open 同用", "Cannot combine --pair or --readers with --mode open"))
    text, metadata = prepare(a)
    session = secrets.token_hex(8)
    folder = storage(session)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    doc = dict(session=session, created=stamp(), readers=list(string.ascii_uppercase[:count]),
               prompt=text, prompt_sha256=digest(text.encode()), **metadata)
    save(folder, "session.json", doc)
    (folder / "prompt.txt").write_bytes(text.encode())
    return doc


def independent_group(doc):
    # Older sessions could have two readers and an open prompt containing community records.
    return len(doc["readers"]) > 1 and doc["mode"] in ("free", "directed", "custom")


def collected(doc, folder):
    replies, missing = [], []
    for reader in doc["readers"]:
        if not (folder / (reader + ".json")).is_file():
            missing.append(reader)
            continue
        item = load(folder, reader + ".json")
        if (item.get("reader"), item.get("session"), item.get("prompt_sha256")) != (reader, doc["session"], doc["prompt_sha256"]):
            raise ValueError(tr("首答与题面不匹配", "Answer does not match the prompt"))
        replies.append(item)
    return replies, missing


def answer(a, doc, folder):
    if a.reader not in doc["readers"]:
        raise ValueError(tr("该读者未登记", "This reader is not registered"))
    if a.file == "-":
        data = sys.stdin.buffer.read(MAX_ANSWER + 1)
    else:
        path = Path(a.file)
        if not path.is_file():
            raise ValueError(tr("找不到首答文件", "Answer file not found"))
        with path.open("rb") as f:
            data = f.read(MAX_ANSWER + 1)
    if len(data) > MAX_ANSWER or not data.decode("utf-8-sig").strip():
        raise ValueError(tr("首答或失败说明不能为空，最多 1 MiB", "Supply an answer or failure note up to 1 MiB"))
    if len(a.model) > 200:
        raise ValueError(tr("模型名过长", "Model name too long"))
    row = dict(session=doc["session"], reader=a.reader, outcome=a.outcome, model=a.model,
               saved=stamp(), prompt_sha256=doc["prompt_sha256"], text=data.decode("utf-8-sig"))
    for field in ("method", "conclusion"):
        label = getattr(a, field).strip()
        if len(label) > 80 or (label and not label.isprintable()):
            raise ValueError(tr("请用不超过 80 字的单行标签", "Use single-line labels of at most 80 characters"))
        if label:
            row[field] = label
    if a.minutes is not None:
        if a.minutes <= 0:
            raise ValueError(tr("用时必须为正数", "Minutes must be positive"))
        row["minutes"] = a.minutes
    # A damaged prior answer must not leave this reader with a committed file and no receipt.
    if len(doc["readers"]) > 1:
        collected(doc, folder)
    save(folder, a.reader + ".json", row)
    receipt = {k: v for k, v in row.items() if k != "text"}
    if len(doc["readers"]) > 1:
        _, missing = collected(doc, folder)
        receipt.update(missing_readers=missing, can_reveal=not missing)
    return receipt


def pair_status(replies):
    both = all(row["outcome"] == "answered" for row in replies)
    left, right = (" ".join(row["text"].split()) for row in replies)
    identical = left == right
    if both:
        message = tr("两份均标为实质答卷（answered），仍需人工核实证据。",
                     "Both replies are marked answered. Review the evidence manually.")
    else:
        message = tr("未收齐两份实质答卷（answered）。证据不足或失败说明不能算作验证通过。",
                     "Fewer than two replies are marked answered. Inconclusive results and failure notes cannot count as verification.")
    if identical:
        message += tr(" 两份正文相同（忽略空白差异）。请核实作答独立性，独立作答也可能得出相同结论。",
                      " The texts are identical after whitespace normalization. Check independence. Independent readers can agree.")
    return dict(both_answered=both, identical_text=identical, message=message)


def completed(doc, folder):
    replies, missing = collected(doc, folder)
    if missing:
        names = ", ".join(missing)
        raise ValueError(tr(f"须先保存 {names} 的首答或失败说明", f"First save an answer or failure note for {names}"))
    return replies


def reveal(doc, folder, anonymous=False):
    if anonymous and not independent_group(doc):
        raise ValueError(tr("--anonymous 仅适用于多人盲读", "--anonymous requires a blind reading with --pair or --readers"))
    replies = completed(doc, folder)
    if anonymous:
        texts = [row["text"] for row in replies]
        secrets.SystemRandom().shuffle(texts)
        return dict(prompt=doc["prompt"], answers=texts)
    # Re-read current records, so hidden material is never recovered from a saved comparison.
    result = dict(reading=doc, answers=replies)
    if doc["mode"] != "custom":
        result["paper"] = papers.Catalog(world()).details(doc["key"])
    if independent_group(doc) and len(replies) == 2:
        result["pair"] = pair_status(replies)
    return result


def run(a):
    if a.step == "start":
        doc = start(a)
    else:
        folder = storage(a.session)
        doc = load(folder, "session.json")
        prompt = folder / "prompt.txt"
        slots = doc.get("readers")
        if (not isinstance(slots, list) or not slots or slots != list(string.ascii_uppercase[:len(slots)])
                or doc.get("session") != a.session or prompt.is_symlink()
                or digest(prompt.read_bytes()) != doc.get("prompt_sha256")):
            raise ValueError(tr("题面已改变，请核对原始文件", "Prompt changed. Check the original file."))
    session = doc["session"]
    if a.step == "answer":
        result = answer(a, doc, folder)
        if not a.json:
            print(tr("首答已在本地保存", "First answer saved locally"), a.reader)
            if result.get("missing_readers"):
                names = ", ".join(result["missing_readers"])
                print(tr(f"暂不能揭盲，还缺 {names} 的首答或失败说明。",
                         f"Cannot reveal yet. Missing an answer or failure note for {names}."))
                return
            if independent_group(doc):
                print(tr("已收齐，可以先匿名对照，再揭盲。", "All replies saved. Compare anonymously before full reveal."))
                print(f"python3 tools/hub.py blind reveal {session} --anonymous")
                print(f"python3 tools/hub.py blind report {session} --json")
            print(f"python3 tools/hub.py blind reveal {session}")
    elif a.step == "report":
        result = compare(completed(doc, folder))
        result["mode"] = doc["mode"]
        if not a.json:
            print(tr("仅汇总自报标签与耗时，未核验结论或独立性。", "Self-reported metadata. Correctness and independence are unverified."))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif a.step == "reveal":
        result = reveal(doc, folder, a.anonymous)
        if not a.json:
            if a.anonymous:
                print(result["prompt"], end="")
                for i, text in enumerate(result["answers"], 1):
                    print(f"\n{tr('答卷', 'Reply')} {i}\n{text}")
                return
            if "pair" in result:
                print(result["pair"]["message"])
            for row in result["answers"]:
                print(f"\n{row['reader']} · {row['outcome']} · {row['model']}\n{row['text']}")
            if "paper" in result:
                related = result["paper"]["related"]
                print(tr("同一文献的相关记录", "Related records for this paper"), len(related))
                for r in related:
                    print(f"{r['title']} [{r['id']}] · {r['by']} · {r['status']}\n{r['url']}")
            print(tr("先比较版本、命题和假设，再对照计算。首答未提交，不改变验证状态。",
                     "Compare editions, claims and assumptions before calculations. No submission or status change."))
    else:
        result = dict(session=session, mode=doc["mode"], readers=doc["readers"], prompt=doc["prompt"])
        if not a.json:
            print(doc["prompt"], end="")
            if a.step == "start":
                print(tr("\n新会话只接收题面", "\nSend only this prompt to a fresh session"),
                      f".cache/paper-check/blind/{session}/prompt.txt")
                if independent_group(doc):
                    print(tr("每位读者各用独立新会话。请避免在正文中透露身份或模型，匿名对照会保留原文。",
                             "Use separate fresh sessions. Omit names and models from replies. Anonymous comparison preserves the text."))
                for reader in doc["readers"]:
                    print(f"python3 tools/hub.py blind answer {session} --reader {reader} --file .cache/paper-check/blind/{session}/{reader}.txt")
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
