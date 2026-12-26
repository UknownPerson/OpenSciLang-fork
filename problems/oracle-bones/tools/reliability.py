#!/usr/bin/env python3
"""检验根据用法比较文字的方法是否可靠：取同一个字的两组用例，隐去该字，检查方法能否从五组用例中找出属于同一个字的一组。

  python3 problems/oracle-bones/tools/reliability.py                  检验内置方法
  python3 problems/oracle-bones/tools/reliability.py 程序.py           检验自定义方法
  python3 problems/oracle-bones/tools/reliability.py --set 2          使用第 2 组题目（默认为第 1 组）

题目按每组用例的条数（1、2、4、8 条）分别生成，已释读的字和未释读的字各一套。每个字的用例总数为该条数的 2 倍以上、不足 4 倍，
因此比较的都是出现次数相近的字。重复的卜辞已去除，同一题中的卜辞互不重复，也不来自同一片甲骨。
调整方法时只使用第 1 组题目，最后用第 2 组题目检验一次。

自定义程序从标准输入读取题目（JSON 列表），向标准输出写入答案（JSON 列表，每题为 0 到 4 的编号）。
每题的格式：{"given": [[整条卜辞, 位置], ...], "choices": [五组同样格式的用例]}，被隐去的字写作 ◎。随机选择的正确率约为 20%。
"""
import json, math, random, subprocess, sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / "tools"))
from lib import saved, tr, use
from usage import corpus, features, similarity, weights

ENGLISH = """Check whether a method that compares characters by usage is reliable: take two groups of examples of the same character, hide the character, and see whether the method finds the second group among five.

  python3 problems/oracle-bones/tools/reliability.py                  check the built-in method
  python3 problems/oracle-bones/tools/reliability.py program.py       check your own method
  python3 problems/oracle-bones/tools/reliability.py --set 2          use question set 2 (set 1 is the default)

Questions are generated separately for groups of 1, 2, 4 and 8 examples, and separately for deciphered and undeciphered characters.
Each character has at least 2 and fewer than 4 times that number of examples in total, so characters of similar frequency are compared.
Duplicate inscriptions are removed. Inscriptions within a question do not repeat each other or come from the same piece.
Use set 1 while adjusting a method, and run set 2 once at the end.

The program reads the questions from standard input (a JSON list) and writes the answers to standard output (a JSON list of numbers from 0 to 4).
Each question is {"given": [[inscription, position], ...], "choices": [five groups in the same format]}, with the hidden character written as ◎. Random choice scores about 20%.
"""
SIZES = (1, 2, 4, 8)
SAME = 0.6  # 两条卜辞的用字有六成以上相同时，视为重复
QUESTIONS = 600  # 每组题目中，每种条数、每类字的题数


def words(line):
    return set(line) - {"□", "◎"}


def alike(a, b):
    """用字是否大多相同。两条都没有其他可辨认的字时，也视为重复。"""
    return len(a & b) >= SAME * len(a | b)


def examples(deciphered):
    """字 -> 去重后的用例 [(片号, 隐去该字的卜辞, 用字)]。每片只保留一条。
    合并书写的词（如“十一月”）不计入两类字。"""
    occ = {}
    for piece, lines in corpus():
        for line in lines:
            for ch in dict.fromkeys(line):
                if ch != "□" and (len(ch) == 1 if deciphered else ch.startswith("[")):
                    hidden = ["◎" if c == ch else c for c in line]
                    occ.setdefault(ch, []).append((piece, hidden, words(hidden)))
    out = {}
    for ch, rows in occ.items():
        keep = out[ch] = []
        for row in rows:
            if not any(row[0] == old[0] or alike(row[2], old[2]) for old in keep):
                keep.append(row)
    return out


def pick(rng, rows, n, taken):
    """随机取 n 条与 taken 不重复的用例，数量不足时返回空。"""
    got = []
    for row in rng.sample(rows, len(rows)):
        if not any(row[0] == old[0] or alike(row[2], old[2]) for old in taken + got):
            got.append(row)
            if len(got) == n:
                return got
    return []


def make(rng, occ, size, n=QUESTIONS):
    """生成 n 题，每组 size 条用例。返回 (题目, 答案, 可用的字数)。"""
    pool = sorted(c for c, rows in occ.items() if 2 * size <= len(rows) < 4 * size)
    questions, answers = [], []
    while len(questions) < n:
        # 依次使用全部的字，用完后重新排列
        for ch in rng.sample(pool, len(pool))[:n - len(questions)]:
            own = rng.sample(occ[ch], 2 * size)
            groups, taken = [own[size:]], list(own)
            for other in rng.sample(pool, len(pool)):
                if len(groups) == 5:
                    break
                got = pick(rng, occ[other], size, taken) if other != ch else []
                if got:
                    groups.append(got)
                    taken += got
            if len(groups) < 5:
                raise ValueError(tr("可用的卜辞不足，无法生成题目", "not enough inscriptions to generate the question"))
            order = rng.sample(range(5), 5)
            show = lambda rows: [[line, line.index("◎")] for _, line, _ in rows]
            questions.append({"given": show(own[:size]), "choices": [show(groups[k]) for k in order]})
            answers.append(order.index(0))
    return questions, answers, len(pool)


def neighbours(contexts):
    """前后各两个字。"""
    return features(contexts)


def whole(contexts):
    """整条卜辞的用字，不计位置。"""
    out = {}
    for line, _ in contexts:
        for ch in words(line):
            out[ch] = out.get(ch, 0) + 1
    return out


def scores(question, count):
    bags = [count(c) for c in [question["given"], *question["choices"]]]
    w = weights(bags)
    return [similarity(bags[0], b, w) for b in bags[1:]]


def combined(question):
    """内置方法：两种相似度相加，选最高的一组。"""
    s = [a + b for a, b in zip(scores(question, neighbours), scores(question, whole))]
    return s.index(max(s))


def interval(right, chars, n):
    """正确率的 95% 区间（Wilson）。同一个字会重复出现，因此样本量按字数和题数中较小的计算。"""
    m, z = min(chars, n), 1.96
    p, d = right / n, 1 + z * z / m
    mid, half = (p + z * z / 2 / m) / d, z * math.sqrt(p * (1 - p) / m + z * z / 4 / m / m) / d
    return mid - half, mid + half


def answer(program, questions):
    if not program:
        return [combined(q) for q in questions]
    r = subprocess.run([sys.executable, program], input=json.dumps(questions), capture_output=True, text=True, encoding="utf-8", timeout=600)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    got = json.loads(r.stdout)
    if not isinstance(got, list) or len(got) != len(questions):
        sys.exit(tr("答案的数量与题目不一致", "the number of answers does not match the number of questions"))
    return got


def main(args):
    number = 1
    if "--set" in args:
        i = args.index("--set")
        if args[i + 1:i + 2] not in (["1"], ["2"]):
            sys.exit(tr("--set 只能是 1 或 2", "--set must be 1 or 2"))
        number = int(args[i + 1])
        del args[i:i + 2]
    if len(args) > 1 or args and args[0].startswith("-"):
        sys.exit(tr(__doc__, ENGLISH))
    print(tr(f"第 {number} 组题目，每行 {QUESTIONS} 题。随机选择约为 20%。", f"Question set {number}, {QUESTIONS} questions per line. Random choice scores about 20%."))
    for deciphered in (True, False):
        occ = examples(deciphered)
        for size in SIZES:
            questions, answers, chars = make(random.Random(f"{number}-{size}-{deciphered}"), occ, size)
            right = sum(a == b for a, b in zip(answer(args[0] if args else "", questions), answers))
            low, high = interval(right, chars, len(questions))
            kind = tr("已释读" if deciphered else "未释读", "deciphered" if deciphered else "undeciphered")
            print(tr(f"{kind}，每组 {size} 条用例（{chars} 个字）：答对 {right} 题，{right / len(questions):.1%}（95% 区间约 {low:.0%} 到 {high:.0%}）",
                     f"{kind}, {size} example{'s' if size > 1 else ''} per group ({chars} characters): {right} correct, {right / len(questions):.1%} (95% interval about {low:.0%} to {high:.0%})"), flush=True)


if __name__ == "__main__":
    # Windows 的默认编码无法输出部分汉字
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    use(saved())
    main(sys.argv[1:])
