"""H7007 的句例与版面核对。Python 3.9+，无第三方依赖，仅读本地文件。

来源为 OpenSciLang 的 corpus.json 及 Bang Li 等的 OBIMD（CC BY 4.0）。
data.json 对应 OBIMD 4820d2f11a8f45f3347591fdcd5f6466706b0dce。
方框按原项保留，缺字不会补成任意字符。版面分类不参与释读。
"""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data" / "corpus.json"
CORPUS_SHA = "7023442f97d7bbfe42129ba5bf86d7a7e5aeb553532c641f299d66497f74cf36"
SOURCE_SHA = "b504b0d4e7a0126d494c161f5445c5ee4225659ff5e94182685fce35d261aa19"
LABEL = {"帚": "qe26dg343r", "不": "h2mhpxskhk", "好": "oaaqvh5dtf",
         "羴": "51laoswrwb", "戎": "iuouekyjwj"}


def verify(ok, why):
    if not ok:
        raise ValueError(why)


def load(path, digest):
    raw = path.read_bytes()
    verify(hashlib.sha256(raw).hexdigest() == digest, f"{path.name} 数据版本不同")
    return json.loads(raw)


def occurrences(lines, seq):
    seq = tuple(seq)
    for (piece, row), tokens in lines.items():
        for start in range(len(tokens) - len(seq) + 1):
            if tokens[start:start + len(seq)] == seq:
                yield piece, row, start + 1


def four_forms(x, y):
    return (("帚", y), ("帚", x, y), ("帚", "不", y), ("帚", x, "不", y))


def contexts(lines):
    examples = list(occurrences(lines, "帚"))
    print("帚的次数、片数", len(examples), len({p for p, _, _ in examples}))
    verify(len(examples) == 178, "帚总数改变")
    after = Counter()
    for p, n, i in examples:
        tokens = lines[p, n]
        for width in (1, 2, 3):
            if i + width <= len(tokens):
                after[tokens[i:i + width]] += 1
    following = Counter({k[0]: n for k, n in after.items() if len(k) == 1})
    print("帚后一项", following.most_common(5), "条末", len(examples) - sum(following.values()))
    # 每一个完整组合都必然包含最长的形式，故可从它枚举 X 和 Y。
    complete = []
    for triple in sorted(k for k in after if len(k) == 3 and k[1] == "不"):
        x, _, y = triple
        counts = [after[p[1:]] for p in four_forms(x, y)]
        print("X、Y 和四式出现次数", x, y, counts)
        if all(counts):
            complete.append((x, y))
    verify(complete == [("好", "往")], "四式俱全的组合有变")
    for seq in (*four_forms("好", "往"), *four_forms("好", "戎"),
                "帚不", "帚允其戎", "不戎", "弗戎", "戎不", "戎于", "不往",
                "乎帚擇", "乎帚好擇", "帚弗害"):
        print("".join(seq), list(occurrences(lines, seq)))
    verify("H7001" not in {p for p, _ in lines}, "重新核对 H7001")
    # 仅改内存副本，模拟张宇卫例（18）的次序，其他各处保持原样。
    verify(lines["H7003", 1] == tuple("羴戎不"), "H7003 有变")
    alternative = dict(lines)
    alternative["H7003", 1] = tuple("羴不戎")
    print("仅替换 H7003 后的不戎", list(occurrences(alternative, "不戎")))


def layout(first, second):
    # 坐标为左、上、宽、高。只按矩形的水平和垂直投影作描述。
    x, y, w, h = map(int, first.split(","))
    a, b, c, d = map(int, second.split(","))
    if b + d <= y:
        return "右上" if a >= x + w else "左上" if a + c <= x else "上方横向有重合"
    if b >= y + h and a < x + w and a + c > x:
        return "下方横向有重合"
    return "其他"


def source_rows(lines, data, keys):
    pieces = {r["RubbingName"]: r for r in data}

    def ordered(p, n):
        g = pieces[p]["RecordUtilSentenceGroupVoList"][n - 1]
        return sorted(g["RecordUtilOracleCharVoList"], key=lambda c: c["OrderNumber"])

    verify([c.get("Label") for c in ordered("H7003", 1)] ==
           [LABEL[t] for t in "羴戎不"], "原标注中 H7003 次序有变")
    for p, n, i in sorted(keys, key=lambda k: (k[0].startswith("HD"), int(k[0].lstrip("HD")), *k[1:])):
        pair = "".join(lines[p, n][i - 1:i + 1])
        chars = ordered(p, n)[i - 1:i + 1]
        verify([c.get("Label") for c in chars] == [LABEL[t] for t in pair], (p, n, i))
        first, second = [c["Position"] for c in chars]
        yield p, str(n), str(i), pair, first, second, layout(first, second)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="OBIMD 的 data.json，可选")
    parser.add_argument("--tsv", action="store_true", help="从 --data 重建坐标表，写到标准输出")
    args = parser.parse_args()
    if args.tsv and not args.data:
        parser.error("--tsv 需要 --data")
    verify(not list(occurrences({("片", 1): ("帚",), ("片", 2): ("不",)}, "帚不")), "跨条")
    verify(layout("1,3,2,2", "3,1,1,1") == "右上", "坐标测试")
    lines = {(p, i): tuple(t) for p, g in load(CORPUS, CORPUS_SHA) for i, t in enumerate(g, 1)}
    keys = set(occurrences(lines, "帚好")) | set(occurrences(lines, "帚不"))
    if args.data:
        out = io.StringIO()
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(["片号", "片内行", "帚位", "相邻项", "帚框", "后一项框", "后一项的位置"])
        w.writerows(source_rows(lines, load(args.data, SOURCE_SHA), keys))
        if args.tsv:
            print(out.getvalue(), end="")
            return
    contexts(lines)
    saved = (HERE / "boxes.tsv").read_text(encoding="utf-8")
    if args.data:
        verify(out.getvalue() == saved, "源数据与坐标表不符")
    counts = Counter()
    for p, n, i, pair, a, b, label in list(csv.reader(io.StringIO(saved), delimiter="\t"))[1:]:
        n, i = int(n), int(i)
        keys.remove((p, n, i))
        verify(tuple(pair) == lines[p, n][i - 1:i + 1] and label == layout(a, b), (p, n, i))
        counts[pair, label] += 1
    verify(not keys, "有遗漏")
    print("位置分布", sorted(counts.items()))
    print("通过 释文、字框分类" + ("、原始标签和坐标" if args.data else "（未读取源库）"))


if __name__ == "__main__":
    main()
