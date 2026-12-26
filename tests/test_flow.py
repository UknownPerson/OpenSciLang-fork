"""在临时仓库中测试提交、引用关系、验证状态和各类错误输入。运行：python3 -m unittest discover tests"""
import json, os, re, shutil, subprocess, sys, tempfile, time, unittest, unittest.mock
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
TMP = Path(tempfile.mkdtemp())
ROOT = TMP / "repo"
shutil.copytree(SRC, ROOT, ignore=shutil.ignore_patterns(".git", ".cache", "__pycache__", "entries", "pages", "people", "translations", "files"), symlinks=True)
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".github/scripts"))
import build, check, issues, lib, webform  # noqa: E402

E = "problems/oracle-bones/entries"
TOP = "oracle-bones"


def git(*a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=noreply@github.com", "-c", "commit.gpgsign=false", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout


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
    put(f"{E}/{xid}.md", f"---\nby: {by}\nai: 测试\ndecided: ai\nat: {xid[:15]}\nfrom: {up}\nuses: [{uses}]\nsign: 7b9lf\n{reply}{more}---\n\n# {title or '结果 ' + str(n)}\n\n## 研究过程\n统计了全部用例{extra}\n\n## 依据\n{proof}\n\n## 不确定之处\n用例较少\n\n## 待解决\n增加用例\n")
    return xid


class Flow(unittest.TestCase):
    def setUp(self):
        lib.use("zh")
        shutil.rmtree(ROOT / ".git", ignore_errors=True)
        shutil.rmtree(ROOT / E, ignore_errors=True)
        shutil.rmtree(ROOT / "problems/oracle-bones/files", ignore_errors=True)
        git("init", "-q", "-b", "main")
        ask(TOP, up="", more="check: evidence.py\n")
        ask("way")
        self.first = claim(1)
        git("add", "-A")
        git("commit", "-q", "-m", "x")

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

    def test_template_left(self):
        claim(2, by="bob", title="【一句话】")
        self.bad("有未填写的内容")

    def test_tools_and_new_problem_need_human(self):
        put("tools/lib.py", (ROOT / "tools/lib.py").read_text(encoding="utf-8") + "\n# 改\n")
        put("problems/new-one/entries/new-one.md", "---\nby: bob\nai: 测试\ndecided: ai\nat: 20260101-000000\nfrom:\nuses: []\n---\n\n# 新题\n\n## 待解决\n先看看有什么资料\n")
        r = self.check()
        self.assertEqual((r["errors"], len(r["human"])), ([], 2))
        shutil.rmtree(ROOT / "problems/new-one", ignore_errors=True)
        shutil.copy(SRC / "tools/lib.py", ROOT / "tools/lib.py")

    def test_generated(self):
        put("problems/oracle-bones/pages/way.md", "修改")
        put("community/pages/cases.zh.md", "修改")
        self.assertTrue(check.GENERATED.fullmatch("community/pages/cases.zh.md"))
        self.bad("自动生成")

    def test_link_file(self):
        os.symlink("/etc/passwd", ROOT / E / "20260101-000002-bob-0002.md")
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

    def test_looked_again(self):
        """依据待复查的问题经他人复查后，不再标记。"""
        ask("left", uses=self.first, up="way")
        claim(2, by="bob", about=self.first, result="fails")
        self.assertTrue(lib.world().shaken_at("left"))
        claim(3, by="cat", about="left", result="partly")
        self.assertEqual(lib.world().shaken_at("left"), "")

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
        found, said = [], {}

        def api(path, method="GET", **body):
            path = path.split("/", 3)[3]
            if path == "issues":
                found.append(dict(number=len(found) + 1, id=len(found) + 100, state="open", title=body["title"], body=body["body"]))
                return found[-1]
            if method == "PATCH":
                found[int(path.split("/")[1]) - 1].update({k: v for k, v in body.items() if k in ("title", "body", "state")})

        def pages(path):
            return [dict(body=t) for t in said.get(int(path.split("/")[4]), [])] if "/comments" in path else found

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
        self.assertEqual(run(), {})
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

    def move(self, name, by="ann", mover="bob", more="", committer=None, extra=()):
        """代为搬入一条记录，返回检查结果。"""
        git("checkout", "-q", "-B", "pr", "main")
        put(f"{E}/{name}.md", f"---\nby: {by}\nai: 未注明\ndecided: human\nat: 20260101-000000\nfrom: way\nuses: []\nmoved_by: {mover}\nsource: https://example.com/1\n{more}---\n\n# 结果 {name}\n\n## 研究过程\n统计了全部用例\n\n## 依据\n{GOOD}\n\n## 不确定之处\n用例较少\n")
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
                          (dict(more="source: javascript:1\n"), "以 https:// 开头"), (dict(more="paper: 论文 | https://a.b/(1)\n"), "paper 的格式"), (dict(more="kind: 其他\n"), "kind 只能是")]:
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
        """首页简介只取完整的开头几句；正文已经链接的课题不重复列出。"""
        put("problems/zoo/entries/zoo.md", "---\nby: bob\n---\n# 动物\n\n## 背景\n第一句。" + "长" * 80 + "。\n\n第二段。\n")
        self.addCleanup(shutil.rmtree, ROOT / "problems/zoo")
        before = lib.tr(*lib.LANGS)
        self.addCleanup(lib.use, before)
        lib.use("zh")
        text = build.front(lib.world())[1]
        self.assertIn("- [动物](../problems/zoo/README.zh.md)\n\n  第一句。\n", text)
        put("zh/README.md", text.replace("## 参与方式", "[动物](../problems/zoo/README.zh.md)\n\n## 参与方式", 1))
        self.addCleanup(put, "zh/README.md", text)
        self.assertEqual(build.front(lib.world())[1].count("problems/zoo/README.zh.md"), 1)
        lib.use("en")
        self.assertEqual(build.opening("Atoms repel at 1.5 units. Why? " + "x" * 210 + "."), "Atoms repel at 1.5 units. Why?")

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


FORM = {"相关记录编号": "way", "提交类型": "后续研究的结果", "结论": "[7b9lf] 的用法统计", "研究过程": "统计了全部用例", "依据": GOOD, "不确定之处": "_No response_", "待解决": "_No response_", "使用的 AI": "_No response_"}
QUESTION = {"相关记录编号": "way", "问题": "如何排除重复的卜辞", "问题说明": "列出重复的卜辞，并说明判断方法"}

FORM_EN = {"Record ID": "way", "Type of submission": "Result of follow-up research", "Conclusion": "Usage of [7b9lf]", "Method": "Counted every example", "Evidence": GOOD, "Uncertainties": "_No response_", "Open problems": "_No response_", "AI used": "_No response_"}
QUESTION_EN = {"Record ID": "way", "Question": "How can duplicates be excluded?", "Details": "List them"}


class Web(unittest.TestCase):
    setUp = Flow.setUp  # 网页提交与 PR 使用相同的检查

    def form(self, base=FORM, **change):
        body = "\n\n".join(f"### {k}\n\n{v}" for k, v in {**base, **change}.items())
        issue = dict(number=12, created_at="2026-01-02T00:00:00Z", user=dict(login="Eve", id=9))
        w = lib.world()
        path, text, errors = webform.to_entry(webform.read_form(body), issue, w)
        if errors:
            return None, errors
        errors, human, _, _ = check.entries(lib.read_files(), {path: text}, "Eve", ("issue",))
        return lib.Entry(path, text), errors + human

    def test_form(self):
        x, errors = self.form()
        self.assertEqual((errors, x.get("by"), x.get("from"), x.get("decided")), ([], "Eve", "way", "human"))
        x, errors = self.form(相关记录编号=self.first, 提交类型="验证：结果不一致")
        self.assertEqual((errors, x.get("about"), x.get("result"), x.get("from")), ([], self.first, "fails", "way"))

    def test_question(self):
        x, errors = self.form(QUESTION)
        self.assertEqual((errors, x.claim, x.get("from"), x.get("call"), x.gap), ([], False, "way", "yes", "列出重复的卜辞，并说明判断方法"))

    def test_inconclusive_is_a_follow_up_not_a_refutation(self):
        for form, key, value in [(FORM, "提交类型", "未得到结论的尝试"),
                                 (FORM_EN, "Type of submission", "Inconclusive attempt")]:
            x, errors = self.form(form, **{key: value})
            self.assertEqual((errors, x.claim, x.get("from"), x.get("kind")), ([], True, "way", "未得到结论"))
            self.assertFalse(x.get("about") or x.get("result"))

    def test_wrong_type(self):
        self.assertIn("不是问题", "".join(self.form(相关记录编号=self.first, 提交类型="解决了该问题")[1]))
        self.assertIn("不是研究结果", "".join(self.form(提交类型="验证：结果一致")[1]))

    def test_labels(self):
        """表单的栏目名称需要与程序一致。"""
        for name, form in [("zh-contribute", FORM), ("zh-question", QUESTION), ("contribute", FORM_EN), ("question", QUESTION_EN)]:
            text = (SRC / f".github/ISSUE_TEMPLATE/{name}.yml").read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^      label: (.+)$", text, re.M), list(form))
        options = []
        for name in ("zh-contribute", "contribute"):
            text = (SRC / f".github/ISSUE_TEMPLATE/{name}.yml").read_text(encoding="utf-8")
            options += [x.strip('"') for x in re.findall(r"^        - (.+)$", text, re.M)]
        self.assertEqual(options, list(webform.HOW))

    def test_english_form(self):
        """英文表单生成英文小节，错误说明也使用英文。"""
        x, errors = self.form(FORM_EN)
        self.assertEqual((errors, list(x.parts), x.get("redid")), ([], ["研究过程", "依据", "不确定之处"], ""))
        x, errors = self.form(FORM_EN, **{"Record ID": self.first, "Type of submission": "Verification: results agree"})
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
                  if not {"pages", "people", ".git", ".cache", "translations"} & set(p.relative_to(SRC).parts)]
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
