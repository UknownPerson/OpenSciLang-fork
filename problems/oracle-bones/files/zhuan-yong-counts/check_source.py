"""可选的 OBIMD 原标注核对。只读本地 JSON，使用方法见研究记录。

数据源为 Bang Li 等的 OBIMD（CC BY 4.0），版本 4820d2f11a8f45f3347591fdcd5f6466706b0dce。
原图与完整 JSON 不随附。positions.tsv 保留待查标记及多字项的坐标和标签。
"""
import argparse
from collections import Counter
from pathlib import Path

from recount import ANIMAL_SET, HERE, load_json, pairs, read_corpus, require, select, table

DATA_SHA = "b504b0d4e7a0126d494c161f5445c5ee4225659ff5e94182685fce35d261aa19"
META_SHA = "17db8ffebf246571dd004c5ef7c42316e6c6dde74210fbdab466a4067c45de6e"


def align(corpus, data, meta):
    """逐片按数组顺序对齐分组。组内对 OrderNumber 稳定排序，序号本身允许跳号。"""
    by_piece = {item["RubbingName"]: item for item in data}
    require(len(by_piece) == len(data) == len(corpus) == len(dict(corpus)), "片号有重复或片数不同")
    source = {}
    direct = set()
    for piece, lines in corpus:
        item = by_piece[piece]
        groups = item["RecordUtilSentenceGroupVoList"]
        require(len(lines) == len(groups), piece)
        for row, (line, group) in enumerate(zip(lines, groups), 1):
            chars = sorted(group["RecordUtilOracleCharVoList"], key=lambda x: x["OrderNumber"])
            require(len(line) == len(chars), (piece, row))
            source[piece, row] = item["Rubbing"], group["GroupCategory"], chars
            # 这里只检查映射相容性，不据转写列表重订字义。
            for index, (t, c) in enumerate(zip(line, chars), 1):
                uid = c.get("Label")
                ref = meta.get(uid, {})
                if t == "□":
                    ok = not uid
                elif t.startswith("["):
                    ok = uid and t == "[" + uid[:5] + "]"
                else:
                    ok = t == ref.get("codepoint") or t in ref.get("transcription", [])
                require(ok, (piece, row, index, t, uid))

            # 用源库 Label 的参考码独立找端点。从每个“用”向前查全部“叀”。
            symbols = [meta.get(c.get("Label"), {}).get("codepoint") for c in chars]
            if "叀" in symbols and "用" in symbols:
                require(len({c["OrderNumber"] for c in chars}) == len(chars), (piece, row, "同序号"))
                for j, t in enumerate(symbols):
                    if t == "用":
                        direct.update((piece, row, i, j) for i in range(j) if symbols[i] == "叀")
    return source, direct


def check(corpus, data, meta):
    source, direct = align(corpus, data, meta)
    pool = list(pairs(corpus))
    require(direct == {(p.piece, p.row, p.i, p.j) for p in pool}, "两种端点表不同")
    listing = [("片号", "片内行", "项位", "释文项", "中间原项", "同处动物字", "种类",
                "无动物字的待查字位", "占位框或编号",
                "Rubbing", "GroupCategory", "OrderNumber", "Label", "SeatFont", "Mark", "Position")]
    no_animal, placeholder_or_id = set(), set()
    types = Counter()
    for p in select(pool):
        image, group, chars = source[p.piece, p.row]
        names = [meta.get(c.get("Label"), {}).get("codepoint") for c in chars[p.i + 1:p.j]]
        require(tuple(t for t in names if t in ANIMAL_SET) == p.animals(), (p.piece, p.row, "动物字"))
        for k in range(p.i + 1, p.j):
            t = p.line[k]
            if t == "□":
                kind = "方框"
            elif t.startswith("["):
                kind = "编号"
            elif len(t) > 1:
                kind = "多字项"
            else:
                continue
            c = chars[k]
            types[kind, c["SeatFont"], c["Mark"]] += 1
            key = p.piece, p.row, k + 1
            if kind != "多字项" and not p.animals():
                no_animal.add(key)
            if kind == "编号" or c["SeatFont"] == 1:
                placeholder_or_id.add(key)
            listing.append((p.piece, p.row, k + 1, t, " ".join(p.middle), "".join(p.animals()),
                            kind, int(key in no_animal), int(key in placeholder_or_id),
                            image, group, c["OrderNumber"], c.get("Label") or "",
                            c["SeatFont"], c["Mark"], c["Position"]))
    require(len(no_animal) == len(placeholder_or_id) == 32, "两份字位表长度改变")
    require(no_animal - placeholder_or_id == {("H15446", 1, 6)}
            and placeholder_or_id - no_animal == {("HD237", 2, 5)}, "两份字位表之差改变")
    different = []
    for piece, row, i, j in sorted(direct):
        chars = source[piece, row][2]
        delta = chars[j]["OrderNumber"] - chars[i]["OrderNumber"]
        if (2 <= j - i <= 5) != (2 <= delta <= 5):
            different.append((piece, row, i + 1, j + 1, j - i - 1, delta - 1))
    # 与逐对清单一样，先列疑例，再列有关多字项，片号按数字排序。
    listing[1:] = sorted(listing[1:], key=lambda r: (
        r[6] == "多字项", r[0].startswith("HD"), int(r[0].lstrip("HD")), r[1], r[2]))
    return table(listing), types, different, len(direct)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("main_character", type=Path)
    parser.add_argument("--tsv", action="store_true", help="以 TSV 输出位置表")
    args = parser.parse_args()
    corpus = read_corpus()
    listing, types, different, n = check(
        corpus, load_json(args.data, DATA_SHA), load_json(args.main_character, META_SHA))
    if args.tsv:
        print(listing, end="")
        return
    print("片、组、项、同条有序对", len(corpus), sum(len(lines) for _, lines in corpus),
          sum(len(line) for _, lines in corpus for line in lines), n)
    print("种类、SeatFont、Mark 及个数", sorted(types.items()))
    print("两组各 32 个字位。前者独有 H15446 第 1 行第 6 项，后者独有 HD237 第 2 行第 5 项。")
    print("直接减序号改变窗口归属（片、行、起、止、实际间隔、序号推算间隔）", different)
    require(listing == (HERE / "positions.tsv").read_text(encoding="utf-8"), "位置表与原标注不符")
    print("PASS  原标注对齐、端点、动物字及位置表")


if __name__ == "__main__":
    main()
