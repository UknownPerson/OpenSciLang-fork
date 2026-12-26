"""复算“叀……用”。Python 3.9+，不联网。默认核对同目录下的逐对清单。

原始释文为 OpenSciLang 整理的 OBIMD（Bang Li 等，CC BY 4.0）。
动物字表及对照数字来自 UknownPerson，出处和方法见同名研究记录。
"""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data" / "corpus.json"
ANIMALS = "牛牢犬廌雞彘羊豚牝豖牡豕馬"
ANIMAL_SET = frozenset(ANIMALS)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_json(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"{path.name} 与研究版本不同")
    return json.loads(data)


def read_corpus():
    return load_json(CORPUS, "7023442f97d7bbfe42129ba5bf86d7a7e5aeb553532c641f299d66497f74cf36")


def split_text(tokens):
    # 只拆释文中的多字项，保留完整的方括号编号。
    return tuple(c for t in tokens for c in ((t,) if t.startswith("[") else t))


@dataclass(frozen=True)
class Pair:
    piece: str
    row: int       # 片内从 1 起
    i: int         # 程序内部下标从 0 起，导出时加 1
    j: int
    line: tuple

    @property
    def middle(self):
        return self.line[self.i + 1:self.j]

    def units(self, split):
        return split_text(self.middle) if split else self.middle

    def animals(self, split=False):
        return tuple(t for t in self.units(split) if t in ANIMAL_SET)

    @property
    def marks(self):
        return sum(t == "□" or t.startswith("[") for t in self.middle)


def pairs(corpus):
    for piece, lines in corpus:
        for row, tokens in enumerate(lines, 1):
            line = tuple(tokens)
            # 确保拆字不会新增“叀”“用”或疑字，故两种切分可共用端点。
            for t in line:
                if len(t) > 1 and not t.startswith("["):
                    require(not set(t) & set("叀用□["), (piece, row, t))
            for i, j in combinations(range(len(line)), 2):
                if line[i] == "叀" and line[j] == "用":
                    yield Pair(piece, row, i, j, line)


def select(pool, low=1, high=4, split=False, first=True):
    # pairs 的输出按原顺序排列。先限制间隔，再为每个“叀”取最早的合格“用”。
    taken = set()
    for p in pool:
        key = p.piece, p.row, p.i
        if low <= len(p.units(split)) <= high and (not first or key not in taken):
            taken.add(key)
            yield p


def counts(rows, split=False):
    animal = [p for p in rows if p.animals(split)]
    unclear = [p for p in rows if p.marks]
    only = [p for p in unclear if not p.animals(split)]
    return (len(rows), len(animal), len(unclear), len(only),
            sum(p.marks for p in unclear), sum(p.marks for p in only))


def table(rows):
    out = io.StringIO()
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerows(rows)
    return out.getvalue()


def pair_table(pool):
    # 四种选法都只取范围内第一个“用”。全表保留更长的和重复的配对。
    groups = [set(select(pool, lo, hi, split)) for lo, hi, split in
              [(1, 4, False), (1, 4, True), (0, 3, False), (1, 3, False)]]
    yield ("片号", "片内行", "中间原项", "所含动物字", "待查字位数", "原间隔", "拆后间隔",
           "原1至4", "拆1至4", "原0至3", "原1至3", "叀位", "用位", "拆后动物字", "整条释文")

    def order(p):
        # 把主分析的疑例集中在表头，方便直接翻查。
        case = p in groups[0] and p.marks > 0
        return not case, p.piece.startswith("HD"), int(p.piece.lstrip("HD")), p.row, p.i, p.j

    for p in sorted(pool, key=order):
        yield (p.piece, p.row, " ".join(p.middle), "".join(p.animals()), p.marks,
               len(p.middle), len(p.units(True)), *(int(p in group) for group in groups),
               p.i + 1, p.j + 1, "".join(p.animals(True)), "".join(p.line))


def controls():
    # 人工微例。跨行拼接、邻接、重复“用”、多字项、编号、非 BMP 字和重叠分类。
    sample = [("sample", [["叀", "牛"], ["用"], ["叀", "用"],
                          ["叀", "□", "[abc12]", "豕", "用", "用"],
                          ["叀", "𠯤", "一", "祖乙", "不", "用"],
                          ["叀", "牛", "叀", "犬", "用"]])]
    pool = list(pairs(sample))
    require(len(pool) == 6, "人工例的行界或端点有误")
    require(counts(list(select(pool))) == (4, 3, 1, 0, 2, 0), "人工例的分组有误")
    require(counts(list(select(pool, split=True)), True) == (3, 3, 1, 0, 2, 0),
            "拆分方括号、多字项或扩展区汉字时出错")
    require(len(list(select(pool, first=False))) == 5, "漏计第二个用")


def compare_translation(rows):
    """检查人工对读表的定位、覆盖和汇总。译文的分句须按所列页码另行核实。"""
    expected = {(p.piece, p.row, p.i + 1, p.j + 1): p
                for p in rows if p.piece.startswith("HD")}
    groups = {name: [] for name in ("用单独成句", "不用单独成句", "用在句内")}
    print("花东片数、配对数", len({p.piece for p in expected.values()}), len(expected))
    with (HERE / "hyz.tsv").open(encoding="utf-8", newline="") as f:
        for v in csv.DictReader(f, delimiter="\t"):
            key = v["片号"], int(v["片内行"]), int(v["叀位"]), int(v["用位"])
            require(key in expected, (key, "重复或多出的配对"))
            p = expected.pop(key)
            require(v["中间原项"] == " ".join(p.middle), (key, "原文不同"))
            group = v["译文处理"]
            require((p.middle[-1] == "不") == (group == "不用单独成句"), (key, "请复查不用"))
            groups[group].append(p)
    require(not expected, ("缺少配对", sorted(expected)))
    for name, group in groups.items():
        print(name, "配对、疑例", len(group), sum(p.marks > 0 for p in group))


def study(pool):
    raw = list(select(pool))
    split = list(select(pool, split=True))
    short = list(select(pool, 0, 3))
    short_no_adjacent = list(select(pool, 1, 3))
    all4 = list(select(pool, 0, 4, first=False))
    unique = list({(p.piece, p.line, p.i, p.j): p for p in raw}.values())
    print("总对数  含动物字对数  疑例数  无动物字疑例数  待查字位数  无动物字的待查字位数")
    for name, rows, cut in [
        ("原项 1–4", raw, False), ("拆字 1–4", split, True),
        ("原项 0–3", short, False), ("原项 1–3", short_no_adjacent, False),
        ("原项 0–4 全配对", all4, False), ("原项 1–4 同片同文合并", unique, False),
        ("原项 1–4 去掉不用", [p for p in raw if p.middle[-1] != "不"], False),
        ("拆字 1–4 去掉不用", [p for p in split if p.middle[-1] != "不"], True),
        ("原项 1–9", list(select(pool, 1, 9)), False),
    ]:
        print(name, counts(rows, cut))
    cases = {p for p in raw if p.marks}
    only = [p for p in cases if not p.animals()]
    require(cases == {p for p in all4 if p.marks} == {p for p in split if p.marks},
            "疑例集合改变")
    print("疑例片数", len({p.piece for p in cases}), "排除动物字后每处待查字位数分布",
          sorted(Counter(p.marks for p in only).items()))
    for label, subset in [("拆字后消失", set(raw) - set(split)),
                          ("0–3 比 1–4 少的疑例", cases - set(short)),
                          ("动物字与待查字位并存", cases - set(only))]:
        print(label, sorted((p.piece, p.row, "".join(p.line)) for p in subset))

    # 直接检验边界与反例，避免数字碰巧相同却指向不同的卜辞。
    def locations(group):
        return {(p.piece, p.row) for p in group}

    require(set(split) < set(raw) and locations(set(raw) - set(split)) == {("HD459", 4), ("HD459", 7)},
            "拆字改变了其他配对")
    require(locations(cases - set(short)) == {("HD198", 8), ("HD198", 12)}, "窗口差异改变")
    require({p for p in short if p.marks} == {p for p in short_no_adjacent if p.marks}
            == cases & set(short), "短间隔引入其他疑例")
    require(locations(cases - set(only)) == {("HD237", 2)}, "重叠项改变")
    require(len(all4) == 144 and locations(set(all4) - set(raw)) ==
            {("H1929", 1), ("H15397", 1), ("H30418", 1), ("H32536", 6), ("HD259", 2)},
            "相邻或第二个用的配对改变")
    require([p for p in split if p.middle[-1] != "不"] == [p for p in raw if p.middle[-1] != "不"],
            "去掉不用后两种切分仍有差异")

    # 在这两个切分、两种配对规则以及所有可观察的非空闭区间内查找 137 / 44。
    largest = max(len(p.units(cut)) for cut in (False, True) for p in pool)
    fits = []
    tested = 0
    for lo, hi in combinations_with_replacement(range(largest + 1), 2):
        for cut, first in product((False, True), repeat=2):
            rows = list(select(pool, lo, hi, cut, first))
            tested += 1
            if counts(rows, cut)[:2] == (137, 44):
                fits.append((lo, hi, cut, first))
    print("同条内有序对", len(pool), "最大间隔", largest, "检验组合", tested)
    print("匹配 137 / 44 的组合（下限，上限，拆字，仅首个）", fits)
    freq = Counter(t for p in split for t in p.animals(True))
    print("拆字 1–4", " ".join(f"{t}{freq[t]}" for t in ANIMALS))
    require(fits == [(1, 4, True, True)], "137 / 44 的匹配组合改变")
    require([freq[t] for t in ANIMALS] == [14, 13, 4, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1],
            "动物字分项与原记录不同")
    require(counts(raw) == (139, 46, 26, 25, 33, 32), "原项计数改变")
    compare_translation(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsv", action="store_true", help="把所有同条配对以 TSV 输出到标准输出")
    args = parser.parse_args()
    controls()
    pool = list(pairs(read_corpus()))
    listing = table(pair_table(pool))
    if args.tsv:
        print(listing, end="")
        return
    study(pool)
    require(listing == (HERE / "pairs.tsv").read_text(encoding="utf-8"), "逐对表与复算不同")
    print("PASS  人工例、逐对表和译文对读表的配对")


if __name__ == "__main__":
    main()
