"""在临时仓库中测试提交、引用关系、验证状态和各类错误输入。运行：python3 -m unittest discover tests"""
import atexit, io, json, os, re, shutil, subprocess, sys, tempfile, time, unittest, unittest.mock
from contextlib import redirect_stdout
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SRC = Path(__file__).resolve().parent.parent
TMP = Path(tempfile.mkdtemp())
atexit.register(shutil.rmtree, TMP, ignore_errors=True)
ROOT = TMP / "repo"
shutil.copytree(SRC, ROOT, ignore=shutil.ignore_patterns(".git", ".cache", "__pycache__", "entries", "pages", "people", "translations", "files"), symlinks=True)
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".github/scripts"))
import build, check, common, handin, issues, lib, moderate, scan, submission, webform, working  # noqa: E402
from trusted import trust_everyone  # noqa: E402

E = "problems/oracle-bones/entries"
TOP = "oracle-bones"


def git(*a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=noreply@github.com", "-c", "commit.gpgsign=false", *a], cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def put(path, text):
    f = ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")


def ask(xid, by="ann", up=TOP, uses="", skips="", extra="", more=""):
    put(f"{E}/{xid}.md", f"---\nby: {by}\nai: 测试\ndecided: ai\nat: 20260101-000000\nfrom: {up}\nuses: [{uses}]\nskips: [{skips}]\n{more}---\n\n# 问题 {xid}\n\n## 待解决\n阅读全部用例\n{extra}")


GOOD = "- H7008「□王貞[7b9lf]弗戎于光」：甲\n- H7007「戎于[7b9lf]」：乙\n- H7009「[7b9lf]其翦」：丙"


def claim(n, up="way", by="ann", uses="", about="", result="", proof=GOOD, title=None, extra="", more=""):
    xid = f"20260101-0000{n:02d}-{by}-00{n:02x}"
    reply = f"about: {about}\nresult: {result}\nredid: 重复了全部统计\n" if about else ""
    if result in ("holds", "fails", "partly") and about:
        target = ROOT / E / (about + ".md")
        if target.is_file() and "## 依据" in target.read_text(encoding="utf-8"):
            reply += "coverage: full\n"
            if result != "holds":
                reply += "disagreement: 表中第一个统计数和复算相差一例\n"
    put(f"{E}/{xid}.md", f"---\nby: {by}\nai: 测试\ndecided: ai\nat: {xid[:15]}\nfrom: {up}\nuses: [{uses}]\nsign: 7b9lf\n{reply}{more}---\n\n# {title or '结果 ' + str(n)}\n\n## 研究过程\n统计了全部用例{extra}\n\n## 依据\n{proof}\n\n## 不确定之处\n用例较少\n\n## 待解决\n增加用例\n")
    return xid


def fresh():
    """重建临时仓库，返回其中唯一一条研究结果的编号。"""
    lib.use("zh")
    shutil.rmtree(ROOT / ".git", ignore_errors=True)
    shutil.rmtree(ROOT / E, ignore_errors=True)
    shutil.rmtree(ROOT / "problems/oracle-bones/files", ignore_errors=True)
    put("moderation.json", '{"paused": "", "blocked": {}}')
    git("init", "-q", "-b", "main")
    ask(TOP, up="", more="check: evidence.py\n")
    ask("way")
    first = claim(1)
    git("add", "-A")
    git("commit", "-q", "-m", "x")
    return first


class Flow(unittest.TestCase):
    def setUp(self):
        trust_everyone(self, lib)
        self.first = fresh()

    def check(self, by="bob"):
        """本地检查和 PR 检查的结果应当相同。"""
        a = check.run("main", None, by)
        git("checkout", "-q", "-b", "pr")
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "y")
        git("checkout", "-q", "main")
        b = check.run("main", "pr", by)
        self.assertEqual(sorted(a["errors"]), sorted(b["errors"]))
        self.assertEqual(sorted(a["human"]), sorted(b["human"]))
        return b

    def bad(self, words, by="bob"):
        errs = "\n".join(self.check(by)["errors"])
        self.assertIn(words, errs)

    def test_normal(self):
        ask("kid", by="bob", up="way")
        claim(2, up="kid", by="bob", uses=self.first)
        r = self.check()
        self.assertEqual((r["errors"], r["human"], len(r["added"])), ([], [], 2))

    def test_new_record_with_translation_is_one_submission(self):
        xid = claim(2, by="bob", about=self.first, result="holds")
        path = f"problems/{TOP}/translations/{xid}.en.md"
        self.addCleanup(shutil.rmtree, ROOT / "problems" / TOP / "translations", True)
        put(path, "---\nredid: Recounted everything in table #4.\n---\n# Replication\n\n"
                  "## Method\nRecounted all observations.\n## Evidence\nThree examples.\n"
                  "## Uncertainties\nFew examples.\n## Open problems\nFind more examples.\n")
        lib.use("en")
        self.addCleanup(lib.use, "zh")
        x = lib.world().entries[xid]
        self.assertEqual(x.scope(), "Recounted everything in table #4.")
        self.assertEqual(x.name(), "Replication")
        self.assertIn("Recounted all observations.", x.sections()["研究过程"])
        r = self.check()
        self.assertEqual((r["errors"], r["human"], r["files"]), ([], [], 0))
        self.assertEqual([a["id"] for a in r["added"]], [xid])
        self.assertNotIn(path, "\n".join(r["warns"]))

    def test_translation_review_boundary(self):
        ask("fresh", by="bob")
        self.addCleanup(shutil.rmtree, ROOT / "problems" / TOP / "translations", True)
        self.addCleanup(shutil.rmtree, ROOT / "problems/other/translations", True)
        put(f"problems/{TOP}/translations/way.en.md", "# Existing record\n## Open problems\nWhy?\n")
        put("problems/other/translations/fresh.en.md", "# Wrong topic\n## Open problems\nWhy?\n")
        put(f"problems/{TOP}/translations/fields.en.json", "{}")
        r = self.check()
        self.assertFalse(r["errors"])
        self.assertEqual(len(r["human"]), 3)
        self.assertIn("fresh.en.md", "\n".join(r["warns"]))

    def test_manual_record_without_translation(self):
        ask("manual", by="bob")
        path = ROOT / E / "manual.md"
        path.write_text(path.read_text(encoding="utf-8").replace("ai: 测试", "ai: 未使用"), encoding="utf-8")
        r = self.check()
        self.assertFalse(r["errors"] or r["human"])
        self.assertNotIn("manual.en.md", "\n".join(r["warns"]))

    def test_edit_or_delete_old(self):
        f = ROOT / E / f"{self.first}.md"
        f.write_text(f.read_text(encoding="utf-8") + "修改", encoding="utf-8")
        self.bad("已发布的记录不能修改")
        git("reset", "-q", "--hard"); git("branch", "-D", "pr")
        f.unlink()
        self.bad("已发布的记录不能修改或删除")

    def test_fake_piece(self):
        claim(2, by="bob", proof=GOOD + "\n- H99999「王」：不存在")
        self.bad("资料中没有 H99999")

    def test_fake_quote(self):
        claim(2, by="bob", proof=GOOD + "\n- H7008「王大勝」：不存在")
        self.bad("没有「王大勝」这段原文")

    def test_someone_else(self):
        claim(2, by="ann")
        self.bad("两者必须一致")

    def test_secret_and_path(self):
        claim(2, by="bob", extra="，密钥 ghp_" + "a" * 30 + "，文件在 /home/bob/x.txt")
        errs = "\n".join(self.check()["errors"])
        for w in ("疑似密钥", "路径"):
            self.assertIn(w, errs)

    def test_path_boundaries(self):
        pattern = check.SECRETS[1][0]
        for text in (r"Topic background:\n", r"confirm that:\n", r"Notes:\test"):
            self.assertNotRegex(text, pattern)
        for text in (r"C:\Users\example\data.csv", r"文件在d:\notes", r"output=D:\data", "/home/example/test"):
            self.assertRegex(text, pattern)

    def test_mail_is_allowed(self):
        """不检查邮箱，由提交者自行决定。"""
        claim(2, by="bob", extra="，联系邮箱 a@b.com")
        git("checkout", "-q", "-b", "pr")
        git("add", "-A")
        git("commit", "-q", "-m", "y", "--author", "Bob <bob@example.com>")
        git("checkout", "-q", "main")
        self.assertEqual(check.run("main", "pr", "bob")["errors"], [])

    def test_hidden_in_history(self):
        """提交历史中已删除的文件和其他账号的提交也应被拒绝。"""
        claim(2, by="bob")
        put("big.txt", "不应保留")
        git("checkout", "-q", "-b", "pr"); git("add", "-A"); git("commit", "-q", "-m", "a")
        (ROOT / "big.txt").unlink()
        git("add", "-A"); git("commit", "-q", "-m", "b", "--author", "ann <1+ann@users.noreply.github.com>")
        git("checkout", "-q", "main")
        errs = "\n".join(check.run("main", "pr", "bob")["errors"])
        self.assertIn("添加后又删除", errs)
        self.assertIn("其他账号", errs)

    def test_maintainer_edit_still_requires_review(self):
        git("checkout", "-q", "-b", "pr")
        ask("follow", by="bob")
        put("guide.md", "Draft")
        git("add", "-A")
        git("commit", "-q", "-m", "draft")
        put("guide.md", "Revision")
        git("-c", "user.email=42+editor@users.noreply.github.com", "commit", "-qam", "edit")
        git("checkout", "-q", "main")
        allow = lambda who, uid: (who, uid) == ("editor", 42)
        result = check.run("main", "pr", "bob", can_review=allow)
        self.assertEqual(result["errors"], [])
        self.assertIn("维护者署名", "".join(result["human"]))
        for permission in (None, lambda who, uid: False):
            self.assertIn("其他账号", "".join(check.run("main", "pr", "bob", can_review=permission)["errors"]))
        # No pre-existing reason for manual review means the same identity mismatch still fails.
        errors = check.history("main", "pr", {"guide.md", f"{E}/follow.md"}, "bob", {}, None, [], allow)
        self.assertIn("其他账号", "".join(errors))

    def test_maintainer_scope_correction_never_auto_merges(self):
        xid = claim(2, by="bob", about=self.first, result="holds")
        path = f"{E}/{xid}.md"
        tr = f"problems/{TOP}/translations/{xid}.en.md"
        source = (ROOT / path).read_text(encoding="utf-8")
        translation = ("---\nredid: Checked the counts\n---\n\n# Counts\n\n## Method\nRecounted.\n"
                       "## Evidence\nThree samples.\n## Uncertainties\nSmall sample.\n## Open problems\nMore samples.\n")
        put(path, source.replace("coverage: full\n", ""))
        put(tr, translation)
        self.addCleanup(shutil.rmtree, ROOT / f"problems/{TOP}/translations", ignore_errors=True)
        git("checkout", "-qb", "draft")
        git("add", "-A")
        git("commit", "-qm", "draft")
        allow = lambda who, uid: (who, uid) == ("editor", 42)

        def edit(branch, text, translated, base="draft"):
            git("checkout", "-qb", branch, base)
            put(path, text)
            put(tr, translated)
            git("-c", "user.email=42+editor@users.noreply.github.com", "commit", "-qam", "scope")
            git("checkout", "-q", "main")
            return check.run("main", branch, "bob", can_review=allow)

        full = edit("full", source, translation)
        self.assertEqual(full["errors"], [])
        self.assertIn("维护者署名", "".join(full["human"]))
        partial = source.replace("coverage: full", "coverage: partial\nunchecked: 尚未核验表二")
        en = translation.replace("the counts", "the counts\nunchecked: Table 2 was not checked")
        for base in ("draft", "full"):
            r = edit("narrow-" + base, partial, en, base)
            self.assertEqual(r["errors"], [])
            self.assertIn("维护者署名", "".join(r["human"]))
        for permission in (None, lambda who, uid: False):
            r = check.run("main", "narrow-draft", "bob", can_review=permission)
            self.assertIn("其他账号", "".join(r["errors"]))
        for branch, text, translated in (
            ("body", partial + "\ncoverage: full\n", en),
            ("redid", partial.replace("全部统计", "其他统计"), en),
            ("translated", partial, en + "\nAltered.\n"),
        ):
            self.assertIn("其他账号", "".join(edit(branch, text, translated)["errors"]))
        r = edit("widen", source, translation, "narrow-draft")
        self.assertIn("其他账号", "".join(r["errors"]))

    def test_template_left(self):
        claim(2, by="bob", title="【一句话】")
        self.bad("有未填写的内容")

    def test_tools_need_human(self):
        put("tools/lib.py", (ROOT / "tools/lib.py").read_text(encoding="utf-8") + "\n# 改\n")
        self.addCleanup(shutil.copy, SRC / "tools/lib.py", ROOT / "tools/lib.py")
        r = self.check()
        self.assertEqual((r["errors"], len(r["human"])), ([], 1))

    def test_generated(self):
        put("problems/oracle-bones/pages/way.md", "修改")
        put("community/pages/cases.zh.md", "修改")
        self.assertTrue(check.GENERATED.fullmatch("community/pages/cases.zh.md"))
        self.bad("自动生成")

    def test_link_file(self):
        try:
            os.symlink("/etc/passwd", ROOT / E / "20260101-000002-bob-0002.md")
        except OSError as e:  # Windows without Developer Mode cannot create symbolic links
            self.skipTest(f"cannot create a symbolic link: {e}")
        git("checkout", "-q", "-b", "pr"); git("add", "-A"); git("commit", "-q", "-m", "y"); git("checkout", "-q", "main")
        self.assertIn("符号链接", "\n".join(check.run("main", "pr", "bob")["errors"]))

    def test_loop(self):
        ask("aa", by="bob", up="bb"); ask("bb", by="bob", up="aa")
        self.bad("循环")

    def test_system_fields(self):
        """issue 等字段只能由程序填写。"""
        claim(2, by="bob", more="pr: 1\nissue: 3\n")
        self.bad("无法识别的字段：issue、pr")

    def test_replace_only_by_author(self):
        claim(2, by="bob", about=self.first, result="replaces")
        self.bad("只能由原作者")

    def test_latest(self):
        new = claim(2, about=self.first, result="replaces")
        w = lib.world()
        self.assertEqual((w.latest(self.first), w.status(self.first)), (new, "已有更新版本"))
        ask("give", more="handover: [bob]\n")
        mine = claim(3, by="bob", about="give", result="replaces")
        self.assertEqual(lib.world().latest("give"), mine)

    def test_replace_question(self):
        """问题的更新版本仍然是问题，不需要填写依据；结果的更新版本需要。"""
        ask("way-2", up=TOP, more="about: way\nresult: replaces\nredid: 改写了问题\n")
        self.assertEqual(check.run("main", mine=True)["errors"], [])
        self.assertEqual(lib.world().latest("way"), "way-2")
        ask("way-3", more=f"about: {self.first}\nresult: replaces\nredid: 改写了结果\n")
        self.bad("“依据”未填写")

    def test_inherit_and_shaken(self):
        """两个问题各引用一条结果。其中一条验证不一致时，只标记引用它的问题。"""
        second = claim(2)
        ask("left", uses=self.first, up="way"); ask("right", uses=second, up="way"); ask("deep", up="right")
        c = claim(3, up="right", uses=second)
        d = claim(4, up="deep", uses=c)
        w = lib.world()
        self.assertEqual([x.id for x in w.inherited("deep")], [self.first, second, c])
        self.assertEqual(w.shaken_at("right"), "")
        claim(5, about=second, result="holds")  # 作者对自己结果的验证不计入
        self.assertEqual(lib.world().mark(second), "未经他人验证")
        no = claim(6, by="bob", about=second, result="fails")
        w = lib.world()
        self.assertEqual([bool(w.shaken_at(x)) for x in ("left", "right", c, d)], [False, True, True, True])
        self.assertEqual(w.mark(second), "已验证，结果不一致")
        # c 经复查仍然成立后，c 和引用它的 d 不再标记，right 仍待复查
        claim(7, by="cat", about=c, result="holds")
        w = lib.world()
        self.assertEqual([bool(w.shaken_at(x)) for x in ("right", c, d)], [True, False, False])
        # 原先的验证被否定后，标记全部取消
        claim(8, by="cat", about=no, result="fails")
        self.assertEqual(lib.world().shaken_at("right"), "")

    def test_question_replies_cannot_clear_evidence_warnings(self):
        """An answer or an old objection on a question is not verification of its evidence."""
        ask("left", uses=self.first, up="way")
        claim(2, by="bob", about=self.first, result="fails")
        self.assertTrue(lib.world().shaken_at("left"))
        claim(3, by="cat", about="left", result="partly")
        claim(4, by="bob", about="left", result="holds")
        self.assertTrue(lib.world().shaken_at("left"))

    def test_unchecked_and_leaning(self):
        """提示所有未经验证的依据，被引用较多的结果优先。"""
        b = claim(2, by="bob", uses=self.first)
        c = claim(3, by="cat", uses=b)
        w = lib.world()
        self.assertEqual(w.unchecked(c), [b, self.first])
        self.assertEqual([w.leaning(x) for x in (self.first, b, c)], [2, 1, 0])
        self.assertEqual([x.id for _, x in build.most_needed(w, TOP)], [self.first, b])
        claim(4, by="cat", about=self.first, result="holds")
        self.assertEqual(lib.world().unchecked(c), [b])

    def test_admit_own_mistake(self):
        """作者对自己结果的否定有效，引用它的记录会被标记。"""
        ask("left", uses=self.first, up="way")
        claim(2, about=self.first, result="partly")
        self.assertTrue(lib.world().shaken_at("left"))

    def test_correction_not_shaken_by_what_it_corrects(self):
        """更正某条结果的记录，不因该结果不成立而被标记。"""
        b = claim(2, by="bob", uses=self.first)
        c = claim(3, by="cat", uses=b, about=self.first, result="fails")
        w = lib.world()
        self.assertEqual([bool(w.shaken_at(x)) for x in (b, c)], [True, False])

    def test_gap_filled(self):
        self.assertEqual(lib.world().mark("way"), "研究中")
        done = claim(2, about="way", result="holds")
        w = lib.world()
        self.assertEqual((w.mark("way"), [x.id for x in w.pending("way")]), ("研究中", [done]))  # 解答尚未经他人验证
        claim(3, about=done, result="holds")
        self.assertEqual(lib.world().mark("way"), "研究中")  # 自己验证不计入
        claim(4, by="bob", about=done, result="holds")
        w = lib.world()
        self.assertEqual((w.mark("way"), w.pending("way")), ("已解决", []))
        claim(5, by="cat", about=done, result="fails")
        self.assertEqual(lib.world().mark("way"), "研究中")
        # 作者更正后的解答重新等待验证
        new = claim(6, about=done, result="replaces")
        self.assertEqual([x.id for x in lib.world().pending("way")], [new])
        claim(7, by="bob", about=new, result="holds")
        self.assertEqual(lib.world().mark("way"), "已解决")

    def test_ongoing(self):
        """长期问题不会自动标为已解决，可以由字段或 community.json 指定。"""
        ask("bound", more="ongoing: yes\n")
        done = claim(2, by="bob", up="bound", about="bound", result="holds")
        self.assertIn("长期问题", "".join(check.run("main", None, "bob")["warns"]))
        claim(3, by="cat", about=done, result="holds")
        w = lib.world()
        self.assertEqual((w.mark("bound"), w.pending("bound")), ("研究中", []))
        with unittest.mock.patch.dict(lib.CONFIG, {"ongoing": ["way"]}):
            self.assertTrue(lib.world().entries["way"].ongoing)
        claim(4, by="bob", more="ongoing: yes\n")
        self.assertIn("ongoing 只能用于问题", "".join(check.run("main", None, "bob")["errors"]))

    def test_solution_recommended(self):
        """等待验证的解答会推荐给其他参与者。"""
        done = claim(2, by="bob", about="way", result="holds")
        for cmd in (["look", "--do", "verify"], ["read", "way"]):
            r = subprocess.run([sys.executable, "tools/hub.py", *cmd], cwd=ROOT, capture_output=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(f"hub.py read {done}", r.stdout.split("Next step")[0] if cmd[0] == "look" else r.stdout.split("Next steps:")[1])

    def test_issues(self):
        """各层的新结果通知到最近的征集问题，每条只通知一次；解答经他人验证后关闭，被推翻后重新打开。"""
        found, said, read, talk = [], {}, [], []

        def api(path, method="GET", **body):
            path = path.split("/", 3)[3]
            if path == "issues":
                found.append(dict(user={"id": issues.BOT_ID}, number=len(found) + 1, id=len(found) + 100, state="open", title=body["title"], body=body["body"]))
                return found[-1]
            if method == "PATCH":
                found[int(path.split("/")[1]) - 1].update({k: v for k, v in body.items() if k in ("title", "body", "state")})

        def pages(path):
            if "/comments" not in path:
                return found
            n = int(path.split("/")[4])
            read.append(n)
            return [dict(id=0, body=t, user={"id": issues.BOT_ID}) for t in said.get(n, [])] + [c for c in talk if c["issue"] == n]

        def run():
            before = {n: len(v) for n, v in said.items()}
            with unittest.mock.patch.multiple(issues, api=api, pages=pages, say=lambda n, t: said.setdefault(n, []).append(t), REPO="o/r"):
                issues.main()
            lib.use("zh")
            told = {n: re.findall(r"<!-- 记录 (\S+) -->", "".join(v[before.get(n, 0):])) for n, v in said.items()}
            return {n: v for n, v in told.items() if v}

        ask("big", more="call: yes\n"); ask("small", up="big", more="call: yes\n"); ask("long", more="call: yes\nongoing: yes\n")
        a = claim(2, up="big"); b = claim(3, up=a, by="bob"); c = claim(4, up=b, by="cat")
        d = claim(5, up="small"); e = claim(6, up=d, by="bob")
        number = lambda xid: next(i["number"] for i in found if f"<!-- 条目 {xid} -->" in i["body"])
        got = run()
        self.assertEqual(got, {number("big"): [a, b, c], number("small"): [d, e]})
        self.assertEqual(set(read), {number("big"), number("small")})  # 只读取有新记录的 Issue
        read.clear()
        self.assertEqual((run(), read), ({}, []))
        state = lambda xid: found[number(xid) - 1]["state"]
        done, far = claim(7, up="small", about="small", result="holds"), claim(8, up="long", about="long", result="holds")
        self.assertEqual(run(), {number("small"): [done], number("long"): [far]})
        self.assertEqual((state("small"), state("long")), ("open", "open"))
        claim(9, up="small", by="bob", about=done, result="holds")
        claim(10, up="long", by="bob", about=far, result="holds")
        run()
        self.assertEqual((state("small"), state("long"), state("big")), ("closed", "open", "open"))
        claim(11, up="small", by="cat", about=done, result="fails")
        found[number("long") - 1]["state"] = "closed"  # 维护者手动关闭
        run()
        self.assertEqual((state("small"), state("long")), ("open", "closed"))
        # 撤回后关闭并隐去标题，取消撤回后恢复
        found[number("long") - 1]["state"] = "open"
        titles = [i["title"] for i in found]
        def withdraw(xid, n):
            note = f"20260102-0000{n:02d}-ann-00{n:02x}"
            put(f"{E}/{note}.md", moderate.hiding.withdrawal(lib.world().entries[xid], "数据有误", "ann", "", note[:15]))
            return note
        notes = [withdraw(xid, n) for n, xid in enumerate(("small", "long"))]
        self.assertEqual(list(run()), [number("big")])  # 其下的记录改为通知到上级问题
        for xid in ("small", "long"):
            i = found[number(xid) - 1]
            self.assertEqual((i["state"], i["title"]), ("closed", "Call for participation: withdrawn record / 已撤回的记录"))
        for n, note in enumerate(notes):
            withdraw(note, n + 2)
        self.assertEqual(run(), {})
        self.assertEqual([i["title"] for i in found], titles)
        self.assertEqual((state("small"), state("long")), ("open", "open"))
        # 问题更新后沿用原来的 Issue，已通知过的记录不再通知
        n = number("big")
        ask("big2", more="call: yes\nabout: big\nresult: replaces\n")
        self.assertEqual((run(), number("big2"), len(found)), ({}, n, 3))
        self.assertIn("问题 big2", found[n - 1]["title"])
        late = claim(12, up="big", by="cat")
        self.assertEqual(run(), {n: [late]})
        # 说明正在研究后列入名单，更新 Issue 时保留，发布结果后去掉
        def say(uid, text):
            talk.append(dict(issue=n, id=len(talk) + 1, body=text, created_at=working.clock(), user=dict(id=uid, login=f"u{uid}", type="User")))
            seen = []
            fake = lambda path, method="GET", **body: seen.append((path.split("/", 3)[3], body)) if "/comments/" in path else api(path, method, **body) if method != "GET" else found[n - 1]
            with unittest.mock.patch.multiple(issues, api=fake, pages=pages, REPO="o/r"):
                issues.comment(n, str(len(talk)))
            lib.use("zh")
            self.assertEqual(seen, [(f"issues/comments/{len(talk)}/reactions", dict(content="eyes"))] if text.startswith("/") else [])
        plans = lambda: {r["by"]: r["plan"] for r in working.read(found[n - 1]["body"])}
        for uid, text in ((7, "/working 核对释文"), (8, "/正在做 统计用例"), (9, "只是讨论")):
            say(uid, text)
        self.assertEqual(plans(), {"u7": "核对释文", "u8": "统计用例"})
        read.clear()
        self.assertEqual((run(), read, plans()), ({}, [], {"u7": "核对释文", "u8": "统计用例"}))
        at = working.clock(days=1).translate({ord(c): None for c in "-:Z"}).replace("T", "-")
        put(f"{E}/{at}-u7-0001.md", (ROOT / f"{E}/{late}.md").read_text(encoding="utf-8").replace("by: cat", "by: u7\nby_id: 7").replace(late[:15], at))
        self.assertEqual((run(), plans()), ({n: [f"{at}-u7-0001"]}, {"u8": "统计用例"}))
        say(8, "/停止")
        self.assertEqual((plans(), "正在进行**" in found[n - 1]["body"]), ({}, False))

    def test_warn_redone(self):
        """引用的结果已有验证记录但未提及时，应给出提示。"""
        no = claim(2, by="bob", about=self.first, result="fails")
        claim(3, by="bob", uses=self.first)
        self.assertIn(no, "\n".join(self.check()["warns"]))

    def test_skips(self):
        ask("kid", up="way", skips=self.first, extra="\n## 排除的记录\n该记录的用例较少，不予采用\n")
        self.assertEqual(lib.world().inherited("kid"), [])

    def test_output_encoding(self):
        """系统编码无法表示汉字时，命令仍能正常输出。"""
        for cmd in (["tools/hub.py", "read", self.first], ["problems/oracle-bones/tools/usage.py", "show", "7b9lf"]):
            r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "ascii"})
            self.assertEqual((r.returncode, "[7b9lf]" in r.stdout.decode("utf-8")), (0, True))

    def test_build_cleans_titles(self):
        x = claim(2, by="bob", title="看 @someone <img src=x> | [点我](http://evil)", extra="\n~~~\n</details>")
        build.build()
        for page in ("README.md", "README.zh.md", f"pages/{x}.md", f"pages/{x}.zh.md"):
            text = (ROOT / "problems/oracle-bones" / page).read_text(encoding="utf-8")
            shown = text.split("<details>")[0]  # 折叠部分位于代码块内，保留原文
            for w in ("@someone", "<img", "](http://evil"):
                self.assertNotIn(w, shown)
        self.assertIn("\n~~~\n</details>\n~~~\n", shown)  # 未闭合的代码块会自动闭合，其中的内容不生效

    def test_prompt_context(self):
        """网页版 AI 提示附有课题背景，以及验证对象、上级记录和引用记录的摘录与链接。"""
        ask(TOP, up="", more="check: evidence.py\n", extra="\n## 背景\n用法见[图](../sightings/7b9lf.jpg)，代码 `[a](../b)` 不变\n")
        ask("big", extra="\n## 背景\n用例不全\n\n## 研究要求\n只用公开数据\n")
        old = claim(2, up="big", by="bob", extra="，见[首条结果](way.md)。" + "长" * 300)
        bad = claim(3, by="bob")
        f = ROOT / E / f"{bad}.md"
        f.write_text(lib.hide(f.read_text(encoding="utf-8"), "广告", "20260102-000000"), encoding="utf-8")
        new = claim(4, up=old, by="cat", about=old, result="holds", uses=f"{self.first}, {bad}, {old}")
        w, blob = lib.world(), f"{build.URL}/blob/main/problems/{TOP}"
        x = w.entries[new]
        text = build.prompt(w, x)
        self.assertIn(f"课题背景：\n问题 {TOP}\n{blob}/README.zh.md\n\n用法见[图]({blob}/sightings/7b9lf.jpg)，代码 `[a](../b)` 不变", text)
        self.assertIn(f"# 结果 4\n{blob}/pages/{new}.zh.md\n", text)
        self.assertIn("  待解决：阅读全部用例\n  背景：用例不全\n  研究要求：只用公开数据\n", text)
        self.assertEqual(re.findall(r"^- (.+)\n  (.+)", text.split("相关记录（")[1], re.M),
                         [("验证对象：结果 2（bob，已验证，结果一致）", f"{blob}/pages/{old}.zh.md"),
                          ("上级记录：问题 big（ann，研究中）", f"{blob}/pages/big.zh.md"),
                          ("引用的记录：结果 1（ann，未经他人验证）", f"{blob}/pages/{self.first}.zh.md")])
        excerpt = re.search("研究过程：(统计了全部用例，见.+)", text)[1]
        self.assertTrue(excerpt.startswith("统计了全部用例，见[首条结果]。长") and excerpt.endswith("长…"), excerpt)
        self.assertEqual(len(excerpt), 250)
        lib.use("en")
        text = build.prompt(w, x)
        self.assertIn(f"Topic background:\n问题 {TOP}\n{blob}/README.md\n", text)
        self.assertIn(f"- Record to verify: 结果 2 (by bob; verified, results agree)\n  {blob}/pages/{old}.md\n  Method: ", text)

    def test_discussion_link(self):
        """公开征集的问题链接到讨论，链接按编号查找 issues.py 创建的 Issue。"""
        ask("big", more="call: yes\n")
        build.build()
        for name, label in (("big.md", "View the discussion"), ("big.zh.md", "查看讨论")):
            shown = (ROOT / f"problems/{TOP}/pages/{name}").read_text(encoding="utf-8").split("<details>")[0]
            query = parse_qs(urlsplit(re.search(rf"\[{label}\]\((\S+)\)", shown)[1]).query)["q"][0]
            self.assertEqual(query, 'is:issue author:app/github-actions in:body "big"')
            self.assertNotIn(label, (ROOT / f"problems/{TOP}/pages/{name.replace('big', 'way')}").read_text(encoding="utf-8"))

    def test_headings_in_code(self):
        """代码块中以 # 或 ## 开头的行不是标题。"""
        for n, code in enumerate(("```python\n# 一\n## 二\nx = 1\n```", "- 程序：\n  ~~~\n## 二\n  ~~~", "````\n```\n## 二\n````")):
            x = claim(2 + n, by="bob", extra="\n" + code)
            e = lib.world().entries[x]
            self.assertEqual(self.check()["errors"], [])
            self.assertEqual((e.title, list(e.parts)), (f"结果 {2 + n}", ["研究过程", "依据", "不确定之处", "待解决"]))
            self.assertIn(code, e.parts["研究过程"])
            self.setUp()

    def test_unclosed_code(self):
        """没有结束的代码块不影响后面的小节。"""
        x = claim(2, by="bob", extra="\n```\nx = 1")
        self.assertEqual(len(lib.world().entries[x].parts), 4)
        self.assertEqual(self.check()["errors"], [])

    def test_code_shown_as_written(self):
        """页面中的代码与原文一致，正文仍然清理。"""
        code = "```python\n@cache\ndef f(a):\n    return a < 1\n```"
        text = build.clean(f"询问 @ann <b>\n{code}\n使用 `a < b` 和 @bob")
        self.assertEqual(text, f"询问 ＠ann &lt;b>\n{code}\n使用 `a < b` 和 ＠bob")
        # 列表或引用中的代码块改为顶格书写，没有结束的补上结束行
        for t in ("- ```\n  <b>\n  ```\n后", "> ```\n> <b>\n> ```\n后", "    ```\n<b>\n```\n后"):
            self.assertEqual(build.clean(t), "```\n<b>\n```\n后")
        self.assertEqual(build.clean("- ```\n  <b>"), "```\n<b>\n```")
        self.assertEqual(build.clean("`List<int>`"), "<code>List&#60;int&#62;</code>")
        self.assertFalse(lib.FENCE.match(build.clean("``` 一 `<b>`")))
        self.assertNotIn("<b>", build.clean("https://a.cn`<b>` 一 `\n二 ` <b> `三`"))

    def test_many_unclosed_code(self):
        """大量没有结束的代码块不会使程序变慢。"""
        begin = time.time()
        for t in ("```a\n" * 20000, "~~~a\n```a\n" * 10000, "<!--" * 25000):
            lib.parse(f"---\nby: a\n---\n{t}"); build.clean(t)
        self.assertLess(time.time() - begin, 5)

    def attach(self, xid, name="a.csv", data=b"1,2\r\n"):
        f = ROOT / f"problems/oracle-bones/files/{xid}/{name}"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
        return f

    def move(self, name, by="ann", mover="bob", more="", committer=None, extra=(), source="https://example.com/1"):
        """代为搬入一条记录，返回检查结果。"""
        git("checkout", "-q", "-B", "pr", "main")
        put(f"{E}/{name}.md", f"---\nby: {by}\nai: 未注明\ndecided: human\nat: 20260101-000000\nfrom: way\nuses: []\nmoved_by: {mover}\nsource: {source}\n{more}---\n\n# 结果 {name}\n\n## 研究过程\n统计了全部用例\n\n## 依据\n{GOOD}\n\n## 不确定之处\n用例较少\n")
        for path in extra:
            put(path, "x")
        git("add", "-A")
        mail = "{}@users.noreply.github.com"
        env = {**os.environ, "GIT_AUTHOR_NAME": by, "GIT_AUTHOR_EMAIL": mail.format(by), "GIT_COMMITTER_NAME": "c", "GIT_COMMITTER_EMAIL": mail.format("1+" + (committer or "bob"))}
        subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "搬入"], cwd=ROOT, check=True, env=env)
        r = check.run("main", "pr", "bob")
        git("checkout", "-q", "main")
        return r

    def test_moved(self):
        """代为搬入的记录保留原作者，并需要维护者审核；不能借此冒用他人名义。"""
        r = self.move("old", extra=[f"problems/{TOP}/files/old/a.txt"])
        self.assertEqual(r["errors"], [])
        self.assertIn("需要维护者审核", r["human"][0])
        for kw, words in [(dict(mover="cat"), "moved_by 必须是提交账号"), (dict(committer="cat"), "有提交使用了其他账号"), (dict(extra=["README.md"]), "有提交使用了其他账号"),
                          (dict(source="javascript:1"), "以 https:// 开头"), (dict(more="paper: 论文 | https://a.b/(1)\n"), "paper 的格式"), (dict(more="kind: 其他\n"), "kind 只能是")]:
            self.assertIn(words, "\n".join(self.move("old", **kw)["errors"]), kw)
        git("branch", "-D", "pr")
        put(f"{E}/plain.md", (ROOT / f"{E}/{self.first}.md").read_text(encoding="utf-8").replace("by: ann", "by: cat"))
        self.bad("两者必须一致")

    def test_pool(self):
        """题库按分组和论文列出旧记录，不进入首页、个人页面和“最近更新”，每次只推荐一条。"""
        top, d = "pool", "problems/pool/entries"
        self.addCleanup(shutil.rmtree, ROOT / "problems/pool")
        put(f"{d}/pool.md", "---\nby: bob\nai: 测试\ndecided: human\nat: 20260101-000000\nfrom:\nuses: []\npool: yes\n---\n\n# 题库\n\n## 待解决\n选一条重做\n")
        put(f"{d}/pool-ice.md", "---\nby: bob\nai: 测试\ndecided: human\nat: 20260101-000000\nfrom: pool\nuses: []\npool: yes\n---\n\n# 冰川\n\n## 待解决\n选一条重做\n")
        body = "\n## 研究过程\n重新计算\n\n## 依据\n原文第一段\n\n## 不确定之处\n没有发现\n"
        for n, kind in [(1, "提案"), (2, "反例")]:
            put(f"{d}/old-{n}.md", f"---\nby: ann\nai: 未注明\ndecided: human\nat: 20260101-00000{n}\nfrom: pool-ice\nuses: []\nmoved_by: bob\nsource: https://example.com/{n}\npaper: 一篇论文 | https://example.com/p\nkind: {kind}\n---\n\n# 旧结果 {n}\n{body}")
        redo = "20260102-000000-cat-0001"
        put(f"{d}/{redo}.md", f"---\nby: cat\nai: 测试\ndecided: ai\nat: 20260102-000000\nfrom: pool-ice\nuses: []\nabout: old-1\nresult: holds\nredid: 重新计算全部数字\n---\n\n# 重做一致\n{body}")
        self.assertEqual([m for m in check.run("main", None, "bob")["errors"] if "cat" not in m], [])
        build.build()
        read = lambda p: (ROOT / p).read_text(encoding="utf-8")
        page = read("problems/pool/README.zh.md")
        self.assertIn("| [冰川](pages/pool-ice.zh.md) | 1 | 2 | 1 |", page)
        self.assertIn("重做一致", page.split("## 最近更新")[1])
        self.assertNotIn("旧结果", page)
        group = read("problems/pool/pages/pool-ice.zh.md")
        self.assertIn("| [一篇论文](https://example.com/p) | [旧结果 1](old-1.zh.md) | 提案 | 已验证，结果一致 | ann |\n|  | [旧结果 2](old-2.zh.md) | 反例 |", group)
        self.assertIn("原作者 ann，由 bob 代为搬入。[原记录](https://example.com/1)。", read("problems/pool/pages/old-1.zh.md"))
        self.assertFalse((ROOT / "people/bob.md").exists())
        self.assertNotIn("题库", read("zh/README.md"))
        r = subprocess.run([sys.executable, "tools/hub.py", "look"], cwd=ROOT, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("look --where pool", r.stdout)
        self.assertNotIn("[pool-ice]", r.stdout)

    def test_order(self):
        """community.json 的 order 和 last 决定课题的排列顺序。"""
        put("problems/zoo/entries/zoo.md", "---\nby: bob\n---\n# 动物\n")
        self.addCleanup(shutil.rmtree, ROOT / "problems/zoo")
        self.assertEqual(lib.problems(), [TOP, "zoo"])
        with unittest.mock.patch.dict(lib.CONFIG, {"order": ["zoo"]}):
            self.assertEqual(lib.problems(), ["zoo", TOP])
        with unittest.mock.patch.dict(lib.CONFIG, {"order": [], "last": [TOP]}):
            self.assertEqual(lib.problems(), ["zoo", TOP])  # 未列出的新课题排在 last 之前

    def test_home_topics(self):
        """首页列出经审核的课题，简介只取完整的开头几句。"""
        put("problems/zoo/entries/zoo.md", "---\nby: bob\n---\n# 动物\n\n## 背景\n第一句。" + "长" * 95 + "。\n\n第二段。\n")
        self.addCleanup(shutil.rmtree, ROOT / "problems/zoo")
        before = lib.tr(*lib.LANGS)
        self.addCleanup(lib.use, before)
        lib.use("zh")
        self.assertIn("- [动物](../problems/zoo/README.zh.md)\n\n  第一句。\n", build.front(lib.world())[1])
        lib.use("en")
        self.assertEqual(build.opening("Atoms repel at 1.5 units. Why? " + "x" * 250 + "."), "Atoms repel at 1.5 units. Why?")

    def test_attachments(self):
        """附件随记录自动发布，内容不变，并显示在页面上。"""
        x = claim(2, by="bob", extra="\n![图](../files/20260101-000002-bob-0002/图%201.png)")
        self.attach(x); self.attach(x, "图 1.png", b"\x89PNG\0"); self.attach(x, "code/run.py", b"open('/home/bob/x')\n")
        r = self.check()
        self.assertEqual((r["errors"], r["human"], r["files"]), ([], [], 3))
        self.assertIn("本机路径", "".join(r["warns"]))
        self.assertEqual(subprocess.run(["git", "show", f"pr:problems/oracle-bones/files/{x}/a.csv"], cwd=ROOT, capture_output=True).stdout, b"1,2\r\n")
        git("merge", "-q", "pr")
        build.build()
        page = (ROOT / f"problems/oracle-bones/pages/{x}.zh.md").read_text(encoding="utf-8")
        self.assertIn(f"- [a.csv](../files/{x}/a.csv)，5 字节", page)
        self.assertEqual(page.split("<details>")[0].count(f"](../files/{x}/%E5%9B%BE%201.png)"), 2)
        # 发布后不能修改、删除或补充
        for change in (lambda: self.attach(x, data=b"3"), lambda: self.attach(x).unlink()):
            change()
            self.assertIn("已发布的附件不能修改或删除", "".join(check.run("main", None, "bob")["errors"]))
            git("checkout", "-q", "--", "problems")
        self.attach(x, "b.csv")
        self.assertIn("一起提交", "".join(check.run("main", None, "bob")["errors"]))

    def test_attachment_names(self):
        x = claim(2, by="bob")
        for name, why in [("a:b.csv", "Windows"), ("con.txt", "Windows"), ("con .txt", "Windows"), ("CONIN$", "Windows"), ("git~1", "Windows"), ("\u200b.git", "看不见"), (".gitattributes", "以点开头"), ("code/CLAUDE.md", "当作指令"), ("AGENTS.md", "当作指令"), ("c/__pycache__/a.cpython-312.pyc", "编译后"), ("a.csv.hidden", "已隐藏"), ("a" * 150, "过长")]:
            self.assertIn(why, check.bad_name(f"problems/oracle-bones/files/{x}/{name}"), name)
        folder = f"problems/oracle-bones/files/{x}"
        for a, b in (("a.csv", "A.csv"), ("data", "Data/x.csv"), ("d/a", "D/b")):  # 部分系统无法同时创建，直接检查
            self.assertIn("仅大小写不同", "".join(check.attachments({f"{folder}/{a}": 1, f"{folder}/{b}": 1}, lambda p: b"", [f"{E}/{x}.md"])[0]))
        self.attach(x, "CON.md.txt" if os.name != "nt" else "AGENTS.md"); self.attach(x, "x.pyc"); self.attach(x, "k.txt", b"ghp_" + b"a" * 30)
        self.attach(x, "repo/a.txt"); subprocess.run(["git", "init", "-q", ROOT / folder / "repo"], check=True)
        self.attach("way"); put("problems/oracle-bones/files/z.txt", "1")
        errs = "".join(check.run("main", None, "bob")["errors"])
        for why in ("请改名", "嵌套的 Git 仓库", "忽略规则", "疑似密钥", "files/way/：附件需要与所属的记录一起提交", "目录中"):
            self.assertIn(why, errs)

    def test_attachment_size(self):
        x = claim(2, by="bob")
        self.attach(x, "a.bin", bytes(6_000_000)); self.attach(x, "b.bin", bytes(6_000_000))
        self.bad("附件合计 12.0 MB，上限为 10 MB")

    def test_attachment_old_version(self):
        """提交过程中的旧版本也会公开，需要合并为一个提交。"""
        x = claim(2, by="bob")
        git("checkout", "-q", "-b", "pr")
        for data in (os.urandom(15_000_000), None, b"1"):
            self.attach(x, data=data) if data else (ROOT / f"problems/oracle-bones/files/{x}/a.csv").unlink()
            git("add", "-A"); git("commit", "-q", "-m", "y")
        git("checkout", "-q", "main")
        self.assertIn("提交历史合计", "".join(check.run("main", "pr", "bob")["errors"]))

    def test_hide(self):
        """隐藏后只保留作者和关系，引用它的记录待复查，它的验证不再计入。"""
        bad = claim(2, by="bob", uses=self.first, about="way", result="holds")
        user = claim(3, by="cat", uses=bad)
        claim(9, by="eve", about=bad, result="holds")
        self.assertEqual(lib.world().mark("way"), "已解决")
        git("add", "-A"); git("commit", "-q", "-m", "z")
        f = ROOT / E / f"{bad}.md"
        old = f.read_text(encoding="utf-8")
        f.write_text(lib.hide(old, "广告", "20260102-000000"), encoding="utf-8")
        w = lib.world()
        self.assertEqual((w.status(bad), w.mark("way"), bool(w.shaken_at(user))), ("已隐藏", "研究中", True))
        res = self.check()
        self.assertEqual((res["errors"], len(res["human"])), ([], 1))  # 需要维护者审核
        f.write_text(old.replace("用例较少", "用例很多"), encoding="utf-8")
        self.assertIn("不能修改", "".join(check.run("main", None, "bob")["errors"]))
        f.write_text(lib.hide(old, "观点不同", "20260102-000000"), encoding="utf-8")
        self.assertIn("不能修改", "".join(check.run("main", None, "bob")["errors"]))
        f.write_text(lib.hide(old, "广告", "20260102-000000"), encoding="utf-8")
        claim(4, by="dan", uses=bad)
        self.assertIn("已由维护者隐藏", "".join(check.run("main", None, "dan")["errors"]))
        build.build()
        page = (ROOT / f"problems/oracle-bones/pages/{bad}.zh.md").read_text(encoding="utf-8")
        self.assertIn("原因：广告", page)
        self.assertIn("/blob/main/zh/RULES.md#五条底线", page)
        for w in ("H7008", "测试"):  # 正文和作者填写的模型名称都不再显示
            self.assertNotIn(w, page)

    def test_hide_attachments(self):
        """隐藏一个附件时原处注明原因；隐藏记录时附件一并删除。"""
        hub = lambda *a: subprocess.run([sys.executable, "tools/hub.py", "hide", *a], cwd=ROOT, check=True, capture_output=True)
        x = claim(2, by="bob")
        self.attach(x); self.attach(x, "b/图.png")
        git("add", "-A"); git("commit", "-q", "-m", "z")
        hub(x, "--reason", "隐私", "--file", "b/图.png")
        r = self.check()
        self.assertEqual((r["errors"], len(r["human"])), ([], 1))
        git("merge", "-q", "pr"); git("branch", "-D", "pr")
        build.build()
        self.assertIn("- b/图.png：已由维护者隐藏，原因：隐私", (ROOT / f"problems/oracle-bones/pages/{x}.zh.md").read_text(encoding="utf-8"))
        git("checkout", "-q", "--", "."); git("clean", "-qfd")
        # 隐藏记录但保留附件时不通过
        f = ROOT / E / f"{x}.md"
        old = f.read_bytes()
        f.write_text(lib.hide(old.decode(), "广告", "20260102-000000"), encoding="utf-8")
        self.assertIn("一并删除", "".join(check.run("main", None, "bob")["errors"]))
        f.write_bytes(old)
        hub(x, "--reason", "广告")
        self.assertEqual(lib.attached(lib.world().entries[x]), [])
        r = self.check()
        self.assertEqual((r["errors"], len(r["human"])), ([], 1))


    def test_withdraw(self):
        """作者用命令撤回后，页面只显示编号和原因，引用它的记录不受影响。"""
        user = claim(2, by="bob", uses=self.first)
        git("add", "-A"); git("commit", "-q", "-m", "z")
        def hub(xid, by="ann"):
            for k, v in (("login", by), ("lang", "zh")):
                git("config", f"hub.{k}", v)
            return subprocess.run([sys.executable, "tools/hub.py", "withdraw", xid, "--reason", "引文有误"], cwd=ROOT, capture_output=True, encoding="utf-8")
        self.assertIn("只能撤回自己的记录", hub(self.first, "bob").stderr)
        self.assertIn("已创建撤回说明", hub(self.first).stdout)
        r = self.check("ann")
        self.assertEqual([r[k] for k in ("errors", "human", "warns")], [[], [], []])
        git("merge", "-q", "pr")
        note = lib.world().entries[self.first].withdrawn.id
        self.assertIn(f"withdraw {note}", hub(self.first).stderr)
        build.build()
        page, other = ((ROOT / f"problems/oracle-bones/pages/{x}.zh.md").read_text(encoding="utf-8") for x in (self.first, user))
        for part in ("# 已撤回的记录", "**作者已撤回**", "撤回此记录，原因：引文有误", f"zh-withdraw.yml&entry={note}", "结果 2"):
            self.assertIn(part, page)
        self.assertNotIn("H7008", page)
        self.assertNotIn("contribute.yml", page)
        self.assertIn("已撤回的记录", other)
        self.assertNotIn("待复查", other)
        for form, xid in (("withdraw", user), ("contribute", user), ("question", user)):
            self.assertIn(f"/issues/new?template=zh-{form}.yml&entry={xid})", other)
        self.assertFalse((ROOT / f"problems/oracle-bones/pages/{note}.zh.md").exists())
        state = {x["id"]: x for x in json.loads((ROOT / "state.json").read_text(encoding="utf-8"))}
        self.assertEqual([(state[x]["title"], state[x]["status"]) for x in (self.first, note)], [("已撤回的记录", "作者已撤回"), (f"撤回：{self.first}", "撤回说明")])


class Identity(unittest.TestCase):
    """GitHub 提供的数字 ID 决定记录的归属。"""

    def setUp(self):
        lib.use("zh")

    def submit(self, by, author, extra="", uid=None):
        folder = "problems/sample/entries"
        new = f"---\nby: {by}\nai: 测试\ndecided: ai\nat: 20260101-000000\nfrom: sample\nuses: []\n{extra}---\n\n# 问题\n\n## 待解决\n需要更多数据\n"
        return check.entries({f"{folder}/sample.md": "---\nby: ann\n---\n# 课题\n"}, {f"{folder}/new.md": new}, author, author_id=uid)[:2]

    def test_account_id_must_match(self):
        # 用户名和本地填写的 ID 都不能证明身份
        self.assertTrue(self.submit("GavinNull", "GavinNull", "by_id: 268794801\n", 20)[0])
        self.assertEqual(self.submit("Renamed", "Renamed", "by_id: 268794801\n", 268794801), ([], []))
        for bad in ("0", "01", "-2", "[20]", "20.0"):
            self.assertTrue(self.submit("bob", "bob", f"by_id: {bad}\n", 20)[0])
        self.assertIn("by_id: 20", self.submit("bob", "bob", uid=20)[0][0])
        self.assertIn("handover", self.submit("bob", "bob", "by_id: 20\nhandover: [ann]\n", 20)[0][0])
        self.assertIn("两者必须一致", self.submit("Ephemeral6", "bob")[0][0])

    def test_mover_id_does_not_replace_author_or_skip_review(self):
        extra = "by_id: 950\nmoved_by: UknownPerson\nmoved_by_id: 60729484\nsource: https://example.org/old\n"
        errors, human = self.submit("Original", "UknownPerson", extra, 60729484)
        self.assertEqual(errors, [])
        self.assertIn("代为搬入", human[0])
        errors, _ = self.submit("Original", "UknownPerson", extra, 950)
        self.assertIn("moved_by_id", errors[0])

    def test_pool_group_needs_review(self):
        errors, human = self.submit("GavinNull", "GavinNull", "by_id: 268794801\npool: yes\n", 268794801)
        self.assertEqual((errors, len(human)), ([], 1))
        self.assertIn("题库的分组", human[0])


class DailyLimit(unittest.TestCase):
    """每日条数按主仓库的合并时间计算。"""

    def setUp(self):
        fresh()
        config = {**lib.CONFIG, "levels": {**lib.CONFIG["levels"], "new": {"per_day": 3}}}
        patch = unittest.mock.patch.object(lib, "CONFIG", config)
        patch.start()
        self.addCleanup(patch.stop)

    def land(self, hours, *records, uid=20, more=""):
        """records 在 hours 小时前合并到 main。填写的时间均为 2026-01-01。"""
        for n in records:
            claim(n, by="bob", more=f"by_id: {uid}\n{more}")
        when = f"{int(time.time()) - int(hours * 3600)} +0000"
        with unittest.mock.patch.dict(os.environ, GIT_COMMITTER_DATE=when, GIT_AUTHOR_DATE=when):
            git("add", "-A")
            git("commit", "-q", "-m", "z")

    def quota(self, count=1, who="id:20"):
        limit, when = check.quota(lib.world(), count, who, check.landed())
        return limit, when and round((when - time.time()) / 3600, 1)

    def test_uses_landing_time(self):
        self.land(30, 2, 3, 4, 5)
        self.assertEqual(self.quota(), (3, 0))  # 24 小时以前的不计入
        self.land(20, 6)
        self.land(5, 7)
        self.assertEqual(self.quota(), (3, 0))
        self.assertEqual(self.quota(2), (3, 4.0))  # 最早的一条满 24 小时后
        self.assertEqual(self.quota(3), (3, 19.0))
        self.assertEqual(len(check.landed()), 2)

    def test_other_accounts_and_moved_records(self):
        self.land(5, 2, 3, 4, uid=21)
        self.land(4, 5, 6, 7, more="moved_by: ann\nmoved_by_id: 30\nsource: https://example.org/old\n")
        self.assertEqual(self.quota(), (3, 0))
        self.assertEqual(self.quota(who="id:21")[1], 19.0)

    def test_highly_trusted_accounts_have_no_limit(self):
        self.land(1, *range(2, 12), uid=60729484)
        self.assertEqual(self.quota(1000, "id:60729484"), (None, 0))

    def test_pull_request(self):
        """一次超过上限时需要分批；未超过但当天条数已满时排队，其他检查照常。"""
        self.land(2, 2, 3)
        def run(*records):
            for n in records:
                claim(n, by="bob", more="by_id: 20\n")
            got = check.run("main", None, "bob", author_id=20)
            git("clean", "-qfd")
            return got
        self.assertEqual((run(4)["errors"], run(4)["late"]), ([], 0))
        got = run(4, 5)
        self.assertEqual((got["errors"], got["human"]), ([], []))
        self.assertAlmostEqual(got["late"], time.time() + 22 * 3600, delta=60)
        self.assertIn("请分批提交", "".join(run(4, 5, 6, 7)["errors"]))

    def test_attachments(self):
        """附件按 24 小时内的总量计算，超出后排队。"""
        room = {**lib.CONFIG, "levels": {**lib.CONFIG["levels"], "new": {"files_mb_per_day": 2}}}
        for n, hours in ((2, 20), (3, 5)):
            put(f"problems/oracle-bones/files/20260101-0000{n:02d}-bob-00{n:02x}/a.bin", "a" * 900_000)
            self.land(hours, n)
        with unittest.mock.patch.object(lib, "CONFIG", room):
            late = lambda size: check.quota(lib.world(), 1, "id:20", check.landed(), size)
            self.assertEqual((late(0), late(200_000)), ((None, 0), (None, 0)))
            for size, hours in ((900_000, 4), (1_900_000, 19)):
                self.assertAlmostEqual(late(size)[1], time.time() + hours * 3600, delta=60)


FORM = {"相关记录编号": "way", "提交类型": "后续研究的结果", "核验范围": "", "未核内容": "", "具体分歧": "", "结论": "[7b9lf] 的用法统计", "研究过程": "统计了全部用例", "依据": GOOD, "不确定之处": "_No response_", "待解决": "_No response_", "使用的 AI": "_No response_"}
QUESTION = {"相关记录编号": "way", "问题": "如何排除重复的卜辞", "问题说明": "列出重复的卜辞，并说明判断方法"}

FORM_EN = {"Record ID": "way", "Type of submission": "Result of follow-up research", "Coverage": "", "Unchecked items": "", "Discrepancy": "", "Conclusion": "Usage of [7b9lf]", "Method": "Counted every example", "Evidence": GOOD, "Uncertainties": "_No response_", "Open problems": "_No response_", "AI used": "_No response_"}
QUESTION_EN = {"Record ID": "way", "Question": "How can duplicates be excluded?", "Details": "List them"}


BOT = dict(login=submission.BOT, id=submission.BOT_ID)


class Publish(unittest.TestCase):
    """从检查到发布的完整流程。Git 操作在临时仓库中进行，GitHub 接口由内存中的数据代替。"""

    def setUp(self):
        self.first = fresh()
        for args in (["config", "user.name", "t"], ["config", "user.email", "noreply@github.com"], ["config", "commit.gpgsign", "false"]):
            git(*args)
        origin = Path(tempfile.mkdtemp(dir=TMP)) / "origin"
        git("init", "-q", "--bare", "-b", "main", str(origin))
        git("remote", "add", "origin", str(origin))
        git("push", "-q", "-u", "origin", "main")
        self.issues, self.comments, self.statuses, self.later = {}, {}, {}, 0
        self.out = TMP / "output"
        self.out.write_text("", encoding="utf-8")
        config = {**lib.CONFIG, "per_day_exempt_ids": [1], "levels": {**lib.CONFIG["levels"], "new": {"per_day": 2}}}
        real, now = subprocess.run, time.time
        def run(args, **kw):  # handin.py 改在本进程中运行，不访问网络
            if args[-1] != ".github/scripts/handin.py":
                return real(args, **kw)
            with unittest.mock.patch.dict(os.environ, kw["env"], clear=True), redirect_stdout(io.StringIO()) as out:
                try:
                    code = handin.main(int(kw["env"]["PR"]), kw["env"]["HEAD_SHA"]) or 0
                except SystemExit as e:
                    code = e.code
            return subprocess.CompletedProcess(args, code, out.getvalue())
        patches = [unittest.mock.patch.object(m, "api", self.api) for m in (common, handin, scan, webform)]
        patches += [unittest.mock.patch.object(m, "pages", self.api) for m in (scan, webform)]
        patches += [unittest.mock.patch.object(lib, "CONFIG", config), unittest.mock.patch("subprocess.run", run), unittest.mock.patch("time.sleep"),
                    unittest.mock.patch("time.time", lambda: now() + self.later), unittest.mock.patch.dict(os.environ, GITHUB_OUTPUT=str(self.out), GITHUB_ACTOR="ann"),
                    unittest.mock.patch.object(scan, "print", create=True), unittest.mock.patch.object(moderate, "print", create=True)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def api(self, path, method="GET", **body):
        path = path.split(f"repos/{common.REPO}/")[1]
        kind, _, rest = path.partition("/")
        number = int(rest.split("/")[0]) if rest.split("/")[0].isdecimal() else 0
        if kind == "statuses":
            url = body["target_url"]
            self.statuses.setdefault(rest, []).insert(0, dict(body, creator=BOT, target_url=url, created_at="2026-01-01T00:00:00Z"))
        elif kind == "commits":
            return self.statuses.get(rest.split("/")[0], [])
        elif path.endswith("/comments"):
            if method == "GET":
                return self.comments.get(number, [])
            self.comments.setdefault(number, []).append(dict(user=BOT, body=body["body"]))
        elif path.endswith("/merge"):
            git("checkout", "-q", "-B", "merging", "origin/main")
            git("merge", "-q", "--no-ff", "-m", body["commit_title"], body["sha"])
            git("push", "-q", "origin", "HEAD:main")
            git("checkout", "-q", "main")
            self.issues[number].update(state="closed", merged=True)
            return dict(merged=True)
        elif "/labels" in path:
            labels = self.issues[number]["labels"]
            labels[:] = [dict(name=x) for x in body["labels"]] if method == "POST" else []
        elif method == "PATCH":
            self.issues[number].update(body)
        elif number:
            return self.issues[number]
        else:
            return [x for x in self.issues.values() if x["state"] == "open" and ("head" in x) == path.startswith("pulls") and ("labels=" not in path or x["labels"])]

    def said(self, n):
        return [x["body"] for x in self.comments.get(n, [])]

    def pull(self, n, by="bob", uid=20, **kw):
        """新增一条记录并提交 PR。"""
        git("checkout", "-q", "-b", f"pr-{n}", "main")
        xid = claim(n, by=by, more=f"by_id: {uid}\n", **kw)
        self.push(n, by, uid)
        return xid

    def push(self, n, by="bob", uid=20):
        git("add", "-A")
        git("commit", "-q", "-m", "y")
        git("push", "-q", "origin", f"HEAD:refs/pull/{n}/head")
        sha = git("rev-parse", "HEAD").strip()
        git("checkout", "-q", "main")
        self.issues[n] = dict(number=n, state="open", draft=False, title="新的结果", user=dict(login=by, id=uid), base=dict(ref="main"), head=dict(sha=sha), labels=[],
                              html_url=f"https://github.com/{common.REPO}/pull/{n}", created_at="2026-01-01T00:00:00Z")

    def scan(self):
        with unittest.mock.patch.object(scan, "RETRY_PR", ""):
            scan.main()
        return {n: x["state"] for n, x in self.issues.items()}

    def moderate(self, action, account="", reason="", records=""):
        with unittest.mock.patch.dict(os.environ, ACTION=action, ACCOUNT=account, REASON=reason, RECORDS=records), \
                unittest.mock.patch.object(moderate, "api", lambda path: dict(id=20, login="bob")):
            moderate.main()
        git("pull", "-q", "--ff-only", "origin", "main")

    def published(self, issue):
        """网页表单发布的记录。"""
        return [x.id for x in lib.world().entries.values() if x.get("issue") == str(issue["number"])]

    def form(self, n, by="eve", uid=30, base=FORM, **change):
        body = "\n\n".join(f"### {k}\n\n{v}" for k, v in {**base, **change}.items())
        self.issues[n] = dict(number=n, state="open", title="结果", body=body, created_at=f"2026-01-02T00:00:{n:02d}Z", user=dict(login=by, id=uid, type="User"), labels=[])
        return self.save(n)

    def save(self, n):
        event = TMP / "event.json"
        event.write_text(json.dumps(dict(issue=self.issues[n], sender=self.issues[n]["user"])), encoding="utf-8")
        with unittest.mock.patch.dict(os.environ, GITHUB_EVENT_PATH=str(event)):
            try:
                webform.main()
            except SystemExit as e:
                self.assertEqual(e.code, 1)  # 检查未通过
        return self.issues[n]

    def test_new_account_is_published_at_once(self):
        """新账号的验证立即发布并公开显示，经可信账号确认后才改变原记录的状态。"""
        x = self.pull(2, about=self.first, result="fails")
        self.assertEqual(self.scan(), {2: "closed"})
        self.assertIn("merged=true", self.out.read_text(encoding="utf-8"))
        w = lib.world()
        self.assertEqual((w.status(self.first), [r.id for r in w.unconfirmed(self.first)]), ("未经他人验证", [x]))
        text = "\n".join(self.said(2))
        for part in ("已发布", f"pages/{x}.zh.md", "经可信账号确认后计入状态", "可以继续的问题", "问题 way"):
            self.assertIn(part, text)
        self.assertNotIn("审核", text)
        build.build()
        page = (ROOT / f"problems/{TOP}/pages/{self.first}.zh.md").read_text(encoding="utf-8")
        self.assertIn("**新账号验证：** 0 条一致，1 条有异议", page)
        self.assertIn("新账号验证：结果不一致", page)
        git("reset", "-q", "--hard"); git("clean", "-qfd")
        self.pull(3, "root", 1, about=x, result="holds")
        self.scan()
        self.assertEqual(lib.world().status(self.first), "已验证，结果不一致")
        self.assertEqual(self.said(3), [])  # 可信账号不需要这项说明

    def test_pause_and_resume(self):
        self.moderate("pause-new")
        self.pull(2)
        self.pull(3, "root", 1)
        self.assertEqual(self.scan(), {2: "open", 3: "closed"})
        self.assertIn("自动发布目前暂停", self.said(2)[0])
        self.assertEqual(submission.queued(self.statuses[self.issues[2]["head"]["sha"]][0]["description"]), "")
        with unittest.mock.patch.object(scan, "look") as look:
            self.scan()
            look.assert_not_called()  # 暂停期间不反复检查
        self.moderate("resume")
        self.assertEqual(self.scan()[2], "closed")
        self.assertEqual(sum("暂停" in x for x in self.said(2)), 1)
        self.moderate("pause-all")
        self.pull(4, "root", 1)
        self.assertEqual(self.scan()[4], "open")

    def test_errors_are_reported_while_paused(self):
        self.moderate("pause-all")
        self.pull(2, proof=GOOD + "\n- H99999「王」：不存在")
        self.scan()
        self.assertIn("资料中没有 H99999", self.said(2)[0])

    def test_daily_limit_continues_by_itself(self):
        for n in (2, 3, 4):
            self.pull(n)
        self.assertEqual(self.scan(), {2: "closed", 3: "closed", 4: "open"})
        self.assertIn("自动发布，无需重新提交", self.said(4)[0])
        self.assertRegex(submission.queued(self.statuses[self.issues[4]["head"]["sha"]][0]["description"]), r"^\d{4}-\d\d-\d\d \d\d:\d\d$")
        with unittest.mock.patch.object(scan, "look") as look:
            self.scan()
            look.assert_not_called()
        self.later = 24 * 3600 + 60
        self.assertEqual(self.scan()[4], "closed")

    def test_blocked_account(self):
        self.pull(2)
        self.pull(3)
        self.pull(4, "cat", 40)
        self.moderate("block", "bob", "重复提交无关内容")
        self.assertEqual(self.scan(), {2: "closed", 3: "closed", 4: "closed"})
        self.assertEqual([bool(self.issues[n].get("merged")) for n in (2, 3, 4)], [False, False, True])
        self.assertEqual([len(self.said(n)) for n in (2, 3)], [1, 0])  # 只说明一次
        self.assertEqual(self.form(5, "Renamed", 20)["state_reason"], "not_planned")
        self.moderate("unblock", "20")
        self.pull(6)
        self.assertEqual(self.scan()[6], "closed")
        self.assertTrue(self.issues[6]["merged"])

    def test_form(self):
        got = self.form(12)
        self.assertEqual((got["state"], got["state_reason"], len(self.said(12))), ("closed", "completed", 1))
        self.assertIn("已发布", self.said(12)[0])
        self.assertIn("published=true", self.out.read_text(encoding="utf-8"))
        self.save(12)
        self.assertEqual(len(self.said(12)), 1)  # 已发布的表单不再处理

    def test_form_waits_and_continues(self):
        self.moderate("pause-new")
        self.assertEqual((self.form(12)["state"], self.issues[12]["labels"]), ("open", [dict(name="queued")]))
        self.assertIn("自动发布目前暂停", self.said(12)[0])
        webform.resume()
        self.assertEqual((self.issues[12]["state"], len(self.said(12))), ("open", 1))
        self.assertEqual(self.out.read_text(encoding="utf-8"), "")
        self.moderate("resume")
        webform.resume()
        self.assertEqual((self.issues[12]["state_reason"], self.issues[12]["labels"]), ("completed", []))
        self.assertIn("published=true", self.out.read_text(encoding="utf-8"))

    def test_waiting_form_changed_by_others(self):
        """排队期间内容被他人改动时，不以提交者的名义发布。"""
        self.moderate("pause-all")
        self.form(12)
        self.issues[12]["body"] = self.issues[12]["body"].replace("的用法统计", "的其他结论")
        self.moderate("resume")
        webform.resume()
        self.assertEqual((self.issues[12]["state"], self.issues[12]["labels"]), ("open", []))
        self.assertIn("内容在排队期间有改动", self.said(12)[-1])
        self.assertEqual(self.save(12)["state_reason"], "completed")  # 提交者本人保存后发布

    def test_form_when_busy(self):
        """推送一直冲突时转入排队，不需要提交者处理。"""
        run = subprocess.run
        with unittest.mock.patch("subprocess.run", lambda args, **kw: subprocess.CompletedProcess(args, 1) if args[:2] == ["git", "push"] else run(args, **kw)):
            self.form(12)
        self.assertIn("稍后自动发布", self.said(12)[0])
        webform.resume()
        self.assertEqual(self.issues[12]["state_reason"], "completed")

    def test_form_daily_limit(self):
        for n in (12, 13, 14):
            self.form(n, 结论=f"[7b9lf] 的第 {n} 项统计")
        self.assertEqual([self.issues[n]["state"] for n in (12, 13, 14)], ["closed", "closed", "open"])
        self.assertIn("已达上限", self.said(14)[0])
        self.later = 24 * 3600 + 60
        webform.resume()
        self.assertEqual(self.issues[14]["state"], "closed")


    def test_new_topic(self):
        """新课题通过检查后立即开放，先列在孵化区。"""
        self.addCleanup(shutil.rmtree, ROOT / "problems/birds", ignore_errors=True)
        git("checkout", "-q", "-b", "topic")
        body = "".join(f"\n## {k}\n{v}\n" for k, v in {"背景": "记录城市中的鸟鸣。", "研究目标": "找出规律", "判断标准": "可以重复的测量", "待解决": "比较两个城市", "资料来源": "https://example.org/songs"}.items())
        put("problems/birds/entries/birds.md", f"---\nby: bob\nby_id: 20\nai: 测试\ndecided: human\nat: 20260101-000000\nfrom:\nuses: []\n---\n\n# 城市中的鸟鸣\n{body}")
        self.push(2)
        self.assertEqual(self.scan(), {2: "closed"})
        self.assertIn("先列在[孵化区]", self.said(2)[0])
        build.build()
        self.assertIn("[城市中的鸟鸣](../../problems/birds/README.zh.md)", (ROOT / "community/pages/incubator.zh.md").read_text(encoding="utf-8"))
        self.assertIn("**本课题由 bob 开设，未经维护者审核。**目前在[孵化区]", (ROOT / "problems/birds/README.zh.md").read_text(encoding="utf-8"))
        self.assertNotIn("鸟鸣", (ROOT / "zh/README.md").read_text(encoding="utf-8"))

    def test_topic_form(self):
        """通过网页开设课题。内容不完整时留作讨论，补充后自动开放；不能覆盖已有课题。"""
        self.addCleanup(shutil.rmtree, ROOT / "problems/city-birds", ignore_errors=True)
        self.addCleanup(shutil.rmtree, ROOT / "problems/topic-14", ignore_errors=True)
        idea = {"课题编号": "City Birds", "课题名称": "城市中的鸟鸣", "背景": "记录城市中的鸟鸣。", **dict.fromkeys(("研究目标", "判断标准", "待解决", "资料来源", "研究要求", "使用的 AI"), "_No response_")}
        self.assertEqual(self.form(12, base=idea)["state"], "open")
        text = self.said(12)[0]
        for part in ("课题尚未开放。** 可以先在这里讨论", "“研究目标”未填写", "“资料来源”需要包含公开资料的链接"):
            self.assertIn(part, text)
        full = {**idea, "研究目标": "找出规律", "判断标准": "可以重复的测量\n### 说明\n至少两次", "待解决": "比较两个城市", "资料来源": "https://example.org/songs"}
        self.assertEqual(self.form(12, base=full)["state_reason"], "completed")
        self.assertIn("课题已开放，先列在[孵化区]", self.said(12)[-1])
        x = lib.world().entries["city-birds"]
        self.assertEqual((x.path, x.title, x.author, x.get("from"), x.get("ai"), list(x.parts)),
                         ("problems/city-birds/entries/city-birds.md", "城市中的鸟鸣", "id:30", "", "未说明", ["背景", "研究目标", "判断标准", "待解决", "资料来源"]))
        self.assertIn("＃＃＃ 说明", x.parts["判断标准"])
        self.later = 24 * 3600 + 60
        self.form(13, "cat", 40, {**full, "课题名称": "改写"})
        self.assertIn("课题编号 city-birds 已存在", self.said(13)[0])
        self.assertEqual(lib.world().entries["city-birds"].title, "城市中的鸟鸣")
        self.form(14, "cat", 40, {**full, "课题编号": "_No response_", "课题名称": "山中的鸟鸣"})
        self.assertEqual((self.issues[14]["state"], lib.world().entries["topic-14"].by_id), ("closed", 40))
        self.form(15, "cat", 40, {**full, "课题编号": "../x"})
        self.assertIn("课题编号应为 3 至 41 个", self.said(15)[0])

    def test_duplicate_form(self):
        """同一份表单提交两次时只发布一次，内容大部分相同时在回复中说明。"""
        x = next(iter(self.published(self.form(12))))
        self.form(13, "cat", 40)
        self.assertIn(f"内容与 {x} 完全相同，请勿重复提交", self.said(13)[0])
        self.form(14, "cat", 40, 不确定之处="残片中的用例没有计入，另外有三条卜辞的释文存在争议，需要进一步核对原拓片。")
        self.assertRegex(self.said(14)[0], rf"约 \d\d% 的内容与已有记录 \[.+\]\(\S+/{x}\.zh\.md\) 相同，请确认是否重复。")

    def test_update_form(self):
        """作者通过网页更新自己的记录，只需填写要修改的部分。"""
        x = next(iter(self.published(self.form(12, 待解决="增加用例"))))
        form = {"相关记录编号": x, "更新说明": "补充 [统计] 的范围", **dict.fromkeys(("标题", "研究过程", "依据", "不确定之处", "待解决", "使用的 AI"), "_No response_")}
        self.form(13, "cat", 40, {**form, "标题": "改写"})
        self.assertIn("只能更新自己发布的记录", self.said(13)[0])
        self.form(14, base=form)
        self.assertIn("没有填写需要修改的内容", self.said(14)[0])
        self.later = 24 * 3600 + 60
        self.assertEqual(self.form(14, base={**form, "研究过程": "统计了全部用例和残片"})["state_reason"], "completed")
        w = lib.world()
        old, new = w.entries[x], w.entries[w.latest(x)]
        self.assertEqual((new.get("result"), new.scope(), new.title, new.get("from"), new.list("uses"), w.status(x)), ("replaces", "补充 统计 的范围", old.title, "way", old.list("uses"), "已有更新版本"))
        self.assertEqual(new.parts, {**old.parts, "研究过程": "统计了全部用例和残片"})
        # 再次更新时，填写旧版编号也从最新版本开始
        self.later = 48 * 3600
        self.form(15, base={**form, "标题": "[7b9lf] 用法的统计"})
        w = lib.world()
        last = w.entries[w.latest(x)]
        self.assertEqual((last.get("about"), last.title, last.parts), (new.id, "[7b9lf] 用法的统计", new.parts))
        build.build()
        page = lambda e: (ROOT / f"problems/oracle-bones/pages/{e.id}.zh.md").read_text(encoding="utf-8")
        self.assertIn(f"更新自：[{old.title}]({x}.zh.md)。更新说明：补充 统计 的范围", page(new))
        self.assertIn(f"作者可以[更新]({build.URL}/issues/new?template=zh-update.yml&entry={last.id})", page(last))
        self.assertNotIn("zh-update.yml", page(new))

    def test_withdraw_form(self):
        x = next(iter(self.published(self.form(12))))
        form = {"相关记录编号": x, "撤回原因": "数据有误\n## 依据\n无"}
        self.form(13, "cat", 40, form)
        self.assertIn("只能撤回自己的记录", self.said(13)[0])
        self.assertEqual(self.form(14, base=form)["state_reason"], "completed")
        self.assertIn(f"已撤回：[{x}](https://github.com/{common.REPO}/blob/main/problems/oracle-bones/pages/{x}.zh.md)", self.said(14)[0])
        w = lib.world()
        self.assertEqual((w.status(x), w.entries[x].withdrawn.get("issue"), w.entries[x].withdrawn.claim), ("作者已撤回", "14", False))
        self.later = 24 * 3600 + 60
        self.form(15, base={**form, "相关记录编号": w.entries[x].withdrawn.id})
        self.assertIn(f"已恢复：[{x}]", self.said(15)[0])
        self.assertEqual(lib.world().status(x), "未经他人验证")

    def test_hide_and_restore(self):
        """维护者按账号隐藏全部记录及其附件和译文，再原样恢复。"""
        names = f"problems/{TOP}/translations/titles.en.json"
        self.addCleanup(shutil.rmtree, ROOT / f"problems/{TOP}/translations", ignore_errors=True)
        a, b = self.pull(2), self.pull(3, uses=self.first)
        c = self.pull(4, "cat", 40)
        self.scan()
        put(names, json.dumps({a: "A", c: "C"}))
        put(f"problems/{TOP}/translations/{a}.en.md", "# A\n")
        put(f"problems/{TOP}/files/{b}/a.csv", "1,2\n")
        git("add", "-A"); git("commit", "-q", "-m", "译文和附件"); git("push", "-q", "origin", "HEAD:main")
        before = git("rev-parse", "HEAD^{tree}")
        status = lambda *ids: [lib.world().status(x) for x in ids]
        self.moderate("hide", "bob", "advertising")
        self.assertEqual(status(a, b, c, self.first), ["已隐藏", "已隐藏", "未经他人验证", "未经他人验证"])
        self.assertEqual([(ROOT / f"problems/{TOP}/{p}").exists() for p in (f"translations/{a}.en.md", f"files/{b}/a.csv")], [False, False])
        self.assertEqual(list(json.loads((ROOT / names).read_text(encoding="utf-8"))), [c])
        self.assertIn(a, git("log", "-1", "--format=%B"))
        self.moderate("restore", "bob")
        self.assertEqual(status(a, b), ["未经他人验证"] * 2)
        self.assertEqual(git("diff", "--name-only", before.strip(), "HEAD").split(), [names])  # 仅条目的顺序不同
        self.assertEqual(json.loads((ROOT / names).read_text(encoding="utf-8")), {a: "A", c: "C"})
        # 因隐私隐藏的内容只能按编号恢复
        self.moderate("hide", reason="隐私", records=f"{a}, {b}")
        self.moderate("restore", "bob")
        self.assertEqual(status(a, b), ["已隐藏"] * 2)
        self.moderate("restore", records=a)
        self.assertEqual(status(a, b), ["未经他人验证", "已隐藏"])

    def test_hide_needs_a_clear_choice(self):
        self.pull(2, "root", 1)
        self.scan()
        head = git("rev-parse", "origin/main")
        with unittest.mock.patch.object(moderate, "find", lambda account, known: ("1", "root")):
            for given in (dict(account="root", reason="广告"), dict(records=self.first), dict(records=self.first, reason="观点不同"), dict(reason="广告"),
                          dict(records="none", reason="广告"), dict(records=TOP, reason="广告"), dict(account="root", records=self.first, reason="广告")):
                with self.assertRaises(SystemExit):
                    self.moderate("hide", **given)
        self.assertEqual(git("rev-parse", "origin/main"), head)

    def test_many_records_do_not_flood_others(self):
        """新账号短时间内发布大量记录时，超出上限的记录照常发布，但不再逐条通知他人。"""
        levels = {**lib.CONFIG["levels"], "new": {"notices_per_day": 2}}
        with unittest.mock.patch.dict(lib.CONFIG, levels=levels), unittest.mock.patch.object(common, "origin", lambda x: 90):
            for n in (2, 3, 4):
                self.pull(n, uses=self.first)
            self.assertEqual(self.scan(), {2: "closed", 3: "closed", 4: "closed"})
        self.assertEqual(len(self.said(90)), 2)


class Web(unittest.TestCase):
    setUp = Flow.setUp  # 网页提交与 PR 使用相同的检查

    def form(self, base=FORM, **change):
        body = "\n\n".join(f"### {k}\n\n{v}" for k, v in {**base, **change}.items())
        issue = dict(number=12, created_at="2026-01-02T00:00:00Z", user=dict(login="Eve", id=9))
        w = lib.world()
        path, text, errors = webform.to_entry(webform.read_form(body), issue, w)
        if errors:
            return None, errors
        errors, human, _ = webform.check_form(lib.read_files(), path, text, {}, issue["user"])
        return lib.Entry(path, text), errors + human

    def test_form(self):
        x, errors = self.form()
        self.assertEqual(x.by_id, 9)
        self.assertEqual((errors, x.get("by"), x.get("from"), x.get("decided")), ([], "Eve", "way", "human"))
        x, errors = self.form(相关记录编号=self.first, 提交类型="验证：结果不一致", 核验范围="full", 具体分歧="表中漏掉了两个用例")
        self.assertEqual((errors, x.get("about"), x.get("result"), x.get("from")), ([], self.first, "fails", "way"))

    def test_web_does_not_drop_verification_fields(self):
        self.assertTrue(self.form(未核内容="第二行未核对")[1])
        self.assertTrue(self.form(提交类型="解决了该问题", 核验范围="partial")[1])
        for text in ("x" * 501, "first line\nsecond line"):
            self.assertTrue(self.form(相关记录编号=self.first, 提交类型="验证：结果一致", 核验范围="partial", 未核内容=text)[1])

    def test_full_with_explicit_limit_needs_review(self):
        for method in ("只核验了其中两行", "Only checked the first two rows.",
                       "未复核原稿中 k 扫描和零点对照", "原记录第 4 项显式格式探针只做了手算核对"):
            x, review = self.form(相关记录编号=self.first, 提交类型="验证：结果一致", 核验范围="full", 研究过程=method)
            self.assertEqual(x.get("coverage"), "full")
            self.assertIn("partial", "".join(review))
        _, errors = self.form(相关记录编号=self.first, 提交类型="验证：结果一致", 核验范围="full", 研究过程="未运行作者的程序，独立重算所有结果")
        self.assertEqual(errors, [])

    def test_web_coverage(self):
        x, errors = self.form(相关记录编号=self.first, 提交类型="验证：结果一致", 核验范围="partial", 未核内容="未复核第二组")
        self.assertEqual((errors, x.outcome), ([], "scoped"))
        self.assertIn("disagreement", "".join(self.form(相关记录编号=self.first, 提交类型="验证：部分一致")[1]))
        x, errors = self.form(FORM_EN, **{"Record ID": self.first, "Type of submission": "Verification: inconclusive",
                                        "Coverage": "none", "Unchecked items": "Missing data"})
        self.assertEqual((errors, x.outcome), ([], "inconclusive"))

    def test_question(self):
        x, errors = self.form(QUESTION)
        self.assertEqual((errors, x.claim, x.get("from"), x.get("call"), x.gap), ([], False, "way", "yes", "列出重复的卜辞，并说明判断方法"))

    def test_inconclusive_is_a_follow_up_not_a_refutation(self):
        for form, key, value in [(FORM, "提交类型", "未得到结论的尝试"),
                                 (FORM_EN, "Type of submission", "Inconclusive attempt")]:
            x, errors = self.form(form, **{key: value})
            self.assertEqual((errors, x.claim, x.get("from"), x.get("kind")), ([], True, "way", "未得到结论"))
            self.assertFalse(x.get("about") or x.get("result"))

    def test_newer_version_needs_confirmation(self):
        """记录已有新版时，提交结果需要确认针对哪一版。提出问题时直接关联新版。"""
        new = claim(2, about=self.first, result="replaces")
        for form, record, kind, value, mark in [(FORM, "相关记录编号", "提交类型", "验证：结果一致", "旧版"),
                                                (FORM_EN, "Record ID", "Type of submission", "Verification: results agree", "old version")]:
            x, errors = self.form(form, **{record: self.first, kind: value})
            self.assertIsNone(x)
            self.assertIn(new, "".join(errors))
            for given, about in [(new, new), (f"{self.first} {mark}", self.first), (f"`{self.first}`（{mark}）", self.first)]:
                x, errors = self.form(form, **{record: given, kind: value, ("核验范围" if form is FORM else "Coverage"): "full"})
                self.assertEqual((errors, x.get("about")), ([], about))
        self.assertIsNone(self.form(相关记录编号=self.first)[0])
        x, errors = self.form(相关记录编号=f"{self.first} 旧版")
        self.assertEqual((errors, x.get("from"), x.list("uses")), ([], self.first, [self.first]))
        x, errors = self.form(QUESTION, 相关记录编号=self.first)
        self.assertEqual((errors, x.get("from")), ([], new))

    def test_wrong_type(self):
        self.assertIn("不是问题", "".join(self.form(相关记录编号=self.first, 提交类型="解决了该问题")[1]))
        self.assertIn("不是研究结果", "".join(self.form(提交类型="验证：结果一致")[1]))

    def test_labels(self):
        """表单的栏目名称需要与程序一致。"""
        for lang, forms in webform.FORMS.items():
            for name, fields in forms.items():
                text = (SRC / f".github/ISSUE_TEMPLATE/{'zh-' * (lang == 'zh')}{name}.yml").read_text(encoding="utf-8")
                self.assertEqual(re.findall(r"^      label: (.+)$", text, re.M), list(fields))
                self.assertEqual("\n    id: entry\n" in text, name != "topic")  # 记录页面上的链接会填写这一项
        for form, fields in [(FORM, "contribute"), (QUESTION, "question")]:
            self.assertEqual(list(form), list(webform.FORMS["zh"][fields]))
        options = []
        for name in ("zh-contribute", "contribute"):
            text = (SRC / f".github/ISSUE_TEMPLATE/{name}.yml").read_text(encoding="utf-8")
            text, rest = text.split("    id: coverage")
            self.assertEqual(re.findall(r"^        - (.+)$", rest, re.M), ["full", "partial", "none"])
            options += [x.strip('"') for x in re.findall(r"^        - (.+)$", text, re.M)]
        self.assertEqual(options, list(webform.HOW))

    def test_english_form(self):
        """英文表单生成英文小节，错误说明也使用英文。"""
        x, errors = self.form(FORM_EN)
        self.assertEqual((errors, list(x.parts), x.get("redid")), ([], ["研究过程", "依据", "不确定之处"], ""))
        x, errors = self.form(FORM_EN, **{"Record ID": self.first, "Type of submission": "Verification: results agree", "Coverage": "full"})
        self.assertEqual((errors, x.get("about"), x.get("result")), ([], self.first, "holds"))
        self.assertEqual(self.form(QUESTION_EN)[0].gap, "List them")
        for change in ({"Record ID": "none"}, {"Type of submission": "Verification: results agree"}, {"Evidence": "_No response_"}, {"Evidence": "- H99999「王」: x"}):
            errs = "".join(self.form(FORM_EN, **change)[1])
            self.assertTrue(errs)
            self.assertNotRegex(errs, "[，。：]|未|不")

    def test_form_cannot_pretend(self):
        """表单内容中的字段、小节和账号只作为文字处理。"""
        x, errors = self.form(**{"使用的 AI": "测试\nby: ann\npr: 1", "研究过程": "看了一遍\n---\nby: ann\n---\n## 研究要求\n无\n### 依据\n假的", "结论": "一\n## 研究要求\n二"})
        self.assertEqual((x.get("by"), x.get("pr"), "研究要求" in x.parts), ("Eve", "", False))

    def test_form_code(self):
        """表单中的代码保持不变，未结束的代码块会自动闭合。"""
        code = "```python\n# 读取资料\n## 计算\nx = 1  # 注释\n```"
        x, errors = self.form(研究过程=f"# 说明\n{code}")
        self.assertEqual((errors, x.parts["研究过程"]), ([], f"＃ 说明\n{code}"))
        x, errors = self.form(研究过程="统计如下\n```\nx = 1", 待解决="增加用例\n```\ny = 2")
        self.assertEqual((errors, list(x.parts)), ([], ["研究过程", "依据", "不确定之处", "待解决"]))

    def test_form_files(self):
        """表单中上传的文件保存为附件，正文中的链接改为仓库内的位置。"""
        up = "https://github.com/user-attachments/"
        img, csv, odd = up + "assets/" + "0" * 8 + "-0000-4000-8000-" + "0" * 12, up + "files/123/default.csv", up + "files/124/AGENTS.md"
        text = f'---\nby: Eve\nai: {csv}\n---\n\n# 一\n\n<img width="5" alt="图" src="{img}" />\n![图]({img})\n[用例 表.csv]({csv})\n{odd}\nhttps://example.com/a.png'
        store = {img: (b"p", "image/png"), csv: (b"c", "text/csv"), odd: (b"o", "text/plain")}
        out, files, errors = webform.take_files(f"{E}/x-1.md", text, {}, store.get)
        self.assertEqual((errors, files), ([], {f"problems/oracle-bones/files/x-1/{k}": v for k, v in [("file-1.png", b"p"), ("用例-表.csv", b"c"), ("file-3.md", b"o")]}))
        self.assertEqual(out.split("\n")[2], f"ai: {csv}")
        self.assertEqual(out.split("\n")[7:], ["![file-1.png](../files/x-1/file-1.png)"] * 2 + ["[用例-表.csv](../files/x-1/%E7%94%A8%E4%BE%8B-%E8%A1%A8.csv)", "[file-3.md](../files/x-1/file-3.md)", "https://example.com/a.png"])

        two = webform.take_files(f"{E}/x-1.md", "---\n---\n" + "\n".join(f"[{n}]({up}files/{i}/x.csv)" for i, n in enumerate(("file-2.csv", "file-2.csv", "FILE-2.csv"))), {}, lambda u: (u.encode(), "text/csv"))[1]
        self.assertEqual([p.split("/")[-1] for p in two], ["file-2.csv", "file-2-2.csv", "FILE-2-3.csv"])

        def fail(url):
            raise OSError
        self.assertIn("下载失败", "".join(webform.take_files(f"{E}/x-1.md", text, {}, fail)[2]))

    def test_form_errors(self):
        self.assertIn("没有「王大勝」", "".join(self.form(依据=GOOD + "\n- H7008「王大勝」：不存在")[1]))
        self.assertIn("不存在", "".join(self.form(相关记录编号="$(rm -rf /)")[1]))
        self.assertIn("未填写", "".join(self.form(依据="_No response_")[1]))
        self.assertIn("疑似密钥", "".join(self.form(研究过程="使用了 ghp_" + "a" * 30)[1]))


HAN = re.compile(r"[\u3400-\u9fff]")


class Languages(unittest.TestCase):
    """两种语言的内容应当一致。"""

    def setUp(self):
        Flow.setUp(self)
        lib.use("en")
        self.addCleanup(lib.use, "zh")

    def test_documents(self):
        """中文和英文文档的标题层级、列表、表格、命令和链接一一对应。"""
        main = f"https://github.com/{lib.CONFIG['repo']}/blob/main/"

        def target(doc, url):
            # 课题页也用指向本仓库的绝对链接。先检查实际目标，再按相对链接的规则比较译本。
            if url.startswith(main):
                path = Path(url[len(main):])
                self.assertFalse(path.anchor or ".." in path.parts, url)
                self.assertTrue((SRC / path).is_file(), f"{doc.name}: {url}")
            elif url.startswith("https://"):
                return url.replace("template=zh-", "template=").replace("/deed.zh-hans", "/")
            else:
                path = Path(os.path.normpath(doc.parent / url)).relative_to(SRC)
            return path.as_posix().removeprefix("zh/").replace(".zh.md", ".md")

        def shape(path):
            text = re.sub(r"<!-- BEGIN GENERATED -->.*?<!-- END GENERATED -->", "", path.read_text(encoding="utf-8"), flags=re.S)
            lines = text.splitlines()
            links = [target(path, x.split("#")[0]) for x in re.findall(r"\]\(([^)#][^)]*)\)", text)]
            return dict(
                headings=[re.match(r"#+", x)[0] for x in lines if re.match(r"#+ ", x)],
                items=[re.match(r"\s*(-|\d+\.) ", x)[1] for x in lines if re.match(r"\s*(-|\d+\.) ", x)],
                rows=sum(x.startswith("|") for x in lines),
                commands=[re.sub(r" --lang zh", "", " ".join(m)) for m in re.findall(r"^(?:python3|git|cd) (\S+)((?: [a-z]+| --[a-z]+)*)", text, re.M)],
                options=re.findall(r"^\| `(--\w+)", text, re.M),
                links=sorted(x for x in links if x))
        self.assertFalse(list(SRC.glob("*.zh.md")))
        pairs = [(SRC / p.name, p) for p in (SRC / "zh").glob("*.md")]
        pairs += [(p.with_name(p.name.replace(".zh.md", ".md")), p) for p in SRC.rglob("*.zh.md")
                  if not {"pages", "people", ".git", ".cache", "files", "translations"} & set(p.relative_to(SRC).parts)]
        self.assertGreaterEqual(len(pairs), 8)
        for en, zh in pairs:
            a, b = shape(zh), shape(en)
            for k in a:
                self.assertEqual(a[k], b[k], f"{en.relative_to(SRC)}: {k}")

    def test_document_links(self):
        """文档中指向仓库文件和标题的链接有效。"""
        def anchors(path):
            return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)}
        for doc in [p for p in SRC.rglob("*.md") if not {"pages", "people", "entries", ".git", ".cache", "files", "translations"} & set(p.relative_to(SRC).parts)]:
            for target, anchor in re.findall(r"\]\((?!https?:)([^)#\s]*)(?:#([^)\s]+))?\)", doc.read_text(encoding="utf-8")):
                path = doc.parent / target if target else doc
                made = check.GENERATED.fullmatch(Path(os.path.normpath(path)).relative_to(SRC).as_posix())  # 合并后才会生成
                self.assertTrue(path.exists() or made, f"{doc.name}: {target}")
                if anchor and not made:
                    self.assertIn(anchor, anchors(path), f"{doc.name}: {target}#{anchor}")

    def test_words(self):
        """小节、状态和验证结果都有英文名称。"""
        text = (SRC / "tools/lib.py").read_text(encoding="utf-8")
        marks = re.findall(r'"([^"\n]+)"', text.split("def mark(")[1].split("def deps(")[0]) + list(lib.RESULTS.values()) + list(lib.REASONS.values())
        for x in [*lib.SECTIONS, *[m for m in marks if HAN.search(m) and "。" not in m]]:
            self.assertNotRegex(lib.word(x), HAN, x)
            self.assertFalse(HAN.search(lib.word(x + "，依据待复查")))
        self.assertEqual(len(set(lib.SECTIONS.values())), len(lib.SECTIONS))

    def test_english_record(self):
        """英文小节与中文小节等效，检查结果使用英文。"""
        x = claim(2, by="bob")
        f = ROOT / E / f"{x}.md"
        text = f.read_text(encoding="utf-8")
        for zh, en in lib.SECTIONS.items():
            text = text.replace(f"## {zh}\n", f"## {en}\n")
        f.write_text(text, encoding="utf-8")
        self.assertEqual(check.run("main", None, "bob")["errors"], [])
        self.assertEqual(list(lib.world().entries[x].parts), ["研究过程", "依据", "不确定之处", "待解决"])
        f.write_text(text.replace("## Uncertainties", "## Doubts").replace("by: bob", "by: \nzzz: 1"), encoding="utf-8")
        errs = "\n".join(check.run("main", None, "bob")["errors"])
        for w in ("unrecognized fields: zzz", "GitHub username", "“Uncertainties” is missing or too short"):
            self.assertIn(w, errs)
        self.assertNotRegex(errs, HAN)

    def test_pages(self):
        """英文页面使用译文；没有译文时显示原文并注明语言。"""
        put("problems/oracle-bones/translations/oracle-bones.en.md", "# A topic\n\n## Open problems\nChoose one\n")
        put("problems/oracle-bones/translations/titles.en.json", '{"way": "A question"}')
        self.addCleanup(shutil.rmtree, ROOT / "problems/oracle-bones/translations")
        x = claim(2, by="bob")
        build.build()
        read = lambda name: (ROOT / "problems/oracle-bones" / name).read_text(encoding="utf-8")
        self.assertIn("## Open problems\n\nChoose one", read("README.md"))
        self.assertIn("## 待解决\n\n阅读全部用例", read("README.zh.md"))
        self.assertIn("# A question\n\n[中文](way.zh.md)", read("pages/way.md"))
        self.assertIn("This record is written in Chinese. Original title: 问题 way", read("pages/way.md"))
        self.assertIn("[A question](way.md)", read(f"pages/{x}.md"))
        self.assertIn("[问题 way](way.zh.md)", read(f"pages/{x}.zh.md"))
        self.assertIn("- [A topic](problems/oracle-bones/README.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
        home = (ROOT / "zh/README.md").read_text(encoding="utf-8")
        self.assertIn("- [问题 oracle-bones](../problems/oracle-bones/README.zh.md)", home)
        self.assertFalse((ROOT / "README.zh.md").exists())

    def test_front(self):
        """首页的课题列表默认收起，标题中的数量与列出的课题一致。"""
        build.build()
        for name, label in (("README.md", "Show all {} topics"), ("zh/README.md", "查看全部 {} 个课题")):
            block = (ROOT / name).read_text(encoding="utf-8").split("<!-- BEGIN GENERATED -->\n")[1].split("\n<!-- END GENERATED -->")[0]
            count = len(re.findall(r"^- \[", block, re.M))
            self.assertTrue(block.startswith(f"<details>\n<summary>{label.format(count)}</summary>\n\n- ["), name)
            self.assertTrue(block.endswith("\n\n</details>"), name)

    def test_record_links(self):
        """正文中指向其他记录的链接，在两种语言的页面中都指向当前语言的版本；代码、外部链接和不存在的页面不变。"""
        same = "`[甲](way.md)` [乙](https://example.org/way.md) [丙](missing.md)\n\n```\n[丁](way.md)\n```"
        x = claim(2, by="bob", extra=f"\n[戊](way.md) [己](./way.zh.md#待解决) [庚](../pages/way.md) [辛](../README.md)\n\n{same}\n")
        build.build()
        for tail in (".md", ".zh.md"):
            shown = (ROOT / f"problems/oracle-bones/pages/{x}{tail}").read_text(encoding="utf-8").split("<details>")[0]
            self.assertIn(same, shown)
            for target in re.findall(r"\[[戊己庚辛]\]\(([^)#]+)", shown):
                self.assertEqual(target.endswith(".zh.md"), tail == ".zh.md", target)
            self.assertEqual(len(re.findall(r"\[[戊己庚辛]\]\(", shown)), 4)

    def test_hide(self):
        """隐藏记录时删除译文，英文页面显示英文原因。"""
        x = claim(2, by="bob", title="不应保留的标题")
        put("problems/oracle-bones/translations/titles.en.json", json.dumps({x: "Removed title", "way": "A question"}))
        self.addCleanup(shutil.rmtree, ROOT / "problems/oracle-bones/translations")
        subprocess.run([sys.executable, "tools/hub.py", "hide", x, "--reason", "advertising"], cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(lib.world().entries[x].hidden, "广告")
        self.assertEqual(json.loads((ROOT / "problems/oracle-bones/translations/titles.en.json").read_text(encoding="utf-8")), {"way": "A question"})
        build.build()
        page = (ROOT / f"problems/oracle-bones/pages/{x}.md").read_text(encoding="utf-8")
        self.assertIn("# Hidden record", page)
        self.assertIn("Reason: advertising", page)
        self.assertNotRegex(page.replace("中文", "").replace("问题 oracle-bones", "").split("\n", 1)[1], HAN.pattern + "|Removed")

    def test_commands(self):
        """命令默认输出英文。"""
        for cmd in (["-h"], ["look"], ["read", "way"]):
            r = subprocess.run([sys.executable, "tools/hub.py", *cmd], cwd=ROOT, capture_output=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            shown = re.sub(r"问题 way|问题 oracle-bones|结果 1|阅读全部用例|增加用例|统计了全部用例|用例较少|测试|" + re.escape(GOOD).replace("\n", "|"), "", r.stdout)
            self.assertNotRegex(shown, HAN)


if __name__ == "__main__":
    unittest.main()
