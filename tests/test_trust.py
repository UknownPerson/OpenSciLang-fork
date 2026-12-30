"""账号等级、验证何时计入状态，以及待核对验证的分配。数据均在内存中构造。"""
import io, json, re, sys, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check, hub, lib  # noqa: E402
from community import assist, profiles  # noqa: E402
from community.activity import Activity  # noqa: E402
from discovery.catalog import Catalog  # noqa: E402
from page_parts import state_of  # noqa: E402

UNVERIFIED, AGREED = "未经他人验证", "已验证，结果一致"
LEVELS = {"new": {"per_day": 5}, "contributor": {"confirmed": 1, "per_day": 15}, "trusted": {"confirmed": 3, "confirmers": 2, "per_day": 50}}
CORE = (1, 2, 3)  # 以下用数字表示账号 ID，1 至 3 为高度可信的账号


class Trust(unittest.TestCase):
    def setUp(self):
        lib.use("zh")
        self.files, self.n = {"problems/topic/entries/topic.md": "---\nby: u1\nby_id: 1\nat: 20260101-000000\n---\n# 课题\n## 背景\n背景\n"}, 0
        config = {**lib.CONFIG, "levels": LEVELS, "per_day_exempt_ids": CORE, "confirm_share": {"base": 0.5, "per_item": 0, "max": 0.5}}
        for name, value in [("CONFIG", config), ("moderation", lambda: {"paused": "", "blocked": self.blocked})]:
            patch = mock.patch.object(lib, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.blocked = {}

    def add(self, by, about="", result="", uses=(), hidden="", at="", topic="topic", question=False, more=""):
        self.n += 1
        xid, at = f"r{self.n:03d}", at or f"202601{1 + self.n // 1440:02d}-{self.n // 60 % 24:02d}{self.n % 60:02d}00"
        reply = f"about: {about}\nresult: {result}\nredid: 全部步骤\n" if about else ""
        gone = f"hidden: {hidden}\nhidden_at: 20260102-000000\n" if hidden else ""
        body = "## 待解决\n问题\n" if question else "## 研究过程\n过程\n\n## 依据\n依据\n\n## 不确定之处\n无\n"
        self.files[f"problems/{topic}/entries/{xid}.md"] = f"---\nby: u{by}\nby_id: {by}\nai: 测试\ndecided: ai\nat: {at}\nfrom: {topic}\nuses: [{', '.join(uses)}]\n{reply}{gone}{more}---\n\n# 记录 {xid}\n\n{body}"
        return xid

    @property
    def w(self):
        return lib.World(self.files)

    def confirmed(self, author, *by):
        """author 的若干条结果，各由一个账号验证一致。"""
        return [self.add(who, about=self.add(author), result="holds") for who in by]

    def test_partial_match_cannot_confirm_solve_or_erase_a_warning(self):
        q = self.add(1, question=True)
        ref = self.add(1)
        answer = self.add(10, about=q, result="holds", uses=[ref])
        self.add(2, about=ref, result="fails")
        partial = self.add(3, about=answer, result="holds", more="coverage: partial\nunchecked: 第二个算例\n")
        user = self.add(2, uses=[answer])
        w = self.w
        self.assertEqual(w.mark(answer), lib.PARTIAL)
        self.assertEqual(w.mark(q), "研究中")
        self.assertEqual(w.level("id:10"), "new")
        self.assertFalse(w.broken_at(answer))
        self.assertTrue(w.shaken_at(answer))
        self.assertIn(answer, w.unchecked(user))
        self.assertEqual(w.result(w.entries[partial]), lib.PARTIAL)
        self.add(2, about=answer, result="holds", more="coverage: full\n")
        self.assertEqual(self.w.status(answer), AGREED)
        self.assertEqual(self.w.mark(q), "已解决")

    def test_partial_match_cannot_confirm_a_new_account_review(self):
        x = self.add(1)
        check = self.add(10, about=x, result="fails")
        self.add(2, about=check, result="holds", more="coverage: partial\nunchecked: 计算未完成\n")
        self.assertEqual(self.w.mark(x), UNVERIFIED)
        self.add(3, about=check, result="holds", more="coverage: full\n")
        self.assertEqual(self.w.mark(x), "已验证，结果不一致")

    def test_scoped_agreement_and_real_discrepancy(self):
        x = self.add(1)
        user = self.add(2, uses=[x])
        self.add(2, about=x, result="inconclusive", more="coverage: none\nunchecked: 数据无法获取\n")
        self.assertEqual(self.w.mark(x), UNVERIFIED)
        self.add(2, about=x, result="holds", more="coverage: partial\nunchecked: 未核对附录\n")
        self.add(3, about=x, result="holds", more="coverage: partial\nunchecked: 未核对正文\n")
        self.assertEqual(self.w.mark(x), lib.PARTIAL)
        self.assertFalse(self.w.shaken_at(user))
        bad = self.add(3, about=x, result="partly", more="coverage: partial\nunchecked: 未核对附录\ndisagreement: 第二行是三，不是四\n")
        self.assertTrue(self.w.shaken_at(user))
        self.assertEqual(self.w.mark(x), "已验证，结论有分歧")
        self.add(2, about=bad, result="fails")
        self.assertEqual(self.w.mark(x), lib.PARTIAL)
        self.assertFalse(self.w.shaken_at(user))

    def test_scoped_check_in_statistics(self):
        from community.study import snapshot
        x = self.add(1)
        scoped = self.add(2, about=x, result="holds", more="coverage: partial\nunchecked: 未获取附录\n")
        skipped = self.add(3, about=x, result="inconclusive", more="coverage: none\nunchecked: 原文不可用\n")
        w = self.w
        stats = snapshot(Activity(Catalog(w)))
        self.assertEqual(stats["metrics"]["verify"]["ids"], [scoped])
        self.assertEqual(stats["metrics"]["disagree"]["ids"], [])
        self.assertEqual(stats["metrics"]["scoped"]["ids"], [scoped])
        self.assertEqual(stats["metrics"]["scoped"]["denominator"], 1)
        self.assertEqual(stats["edges"][0]["coverage"], "partial")
        self.assertFalse(w.counts(w.entries[skipped]))
        self.assertEqual(w.broken_at(x), "")

    def test_new_account_only_shows(self):
        """新账号的验证公开显示，但不改变原记录和引用它的记录；其他新账号附和也不起作用。"""
        x = self.add(1)
        user = self.add(2, uses=[x])
        bad = self.add(10, about=x, result="fails")
        for sock in range(11, 16):
            self.add(sock, about=bad, result="holds")
            self.add(sock, about=x, result="fails")
        w = self.w
        self.assertEqual((w.status(x), w.status(user)), (UNVERIFIED, UNVERIFIED))
        self.assertEqual(len(w.unconfirmed(x)), 6)
        self.assertTrue(state_of(w, w.entries[bad]).startswith("新账号验证：结果不一致"))
        self.assertEqual(w.to_confirm(x), w.unconfirmed(x))

    def test_confirmation_counts(self):
        x = self.add(1)
        user = self.add(2, uses=[x])
        bad = self.add(10, about=x, result="fails")
        ok = self.add(3, about=bad, result="holds")
        w = self.w
        self.assertEqual((w.status(x), w.status(user)), ("已验证，结果不一致", UNVERIFIED + "，依据待复查"))
        self.assertEqual(w.broken_at(x), w.entries[ok].at)  # 从确认时起计入
        self.assertEqual((w.unconfirmed(x), w.why_shaken(user)), ([], [x]))
        self.assertTrue(state_of(w, w.entries[bad]).startswith("验证：结果不一致"))

    def test_refuted_by_trusted_account(self):
        x = self.add(1)
        bad = self.add(10, about=x, result="fails")
        self.add(3, about=bad, result="fails")
        w = self.w
        self.assertEqual((w.status(x), w.valid_replies(x), w.to_confirm(x)), (UNVERIFIED, [], []))

    def test_author_cannot_confirm_own_result(self):
        """原作者不能确认与自己的结果一致的验证，可以承认自己的错误。"""
        x = self.add(1)
        good = self.add(10, about=x, result="holds")
        self.add(1, about=good, result="holds")
        self.assertEqual(self.w.status(x), UNVERIFIED)
        self.add(2, about=good, result="holds")
        self.assertEqual(self.w.status(x), AGREED)
        y = self.add(1)
        self.add(1, about=self.add(10, about=y, result="fails"), result="holds")
        self.assertEqual(self.w.status(y), "已验证，结果不一致")

    def test_original_author_cannot_promote_reviewers_who_agree(self):
        for i, author in enumerate((1, 1, 2)):
            extra = "coverage: partial\nunchecked: 其余条件未核验\n" if i else ""
            review = self.add(10, about=self.add(author), result="holds", more=extra)
            self.add(author, about=review, result="holds")
        self.assertEqual(self.w.level("id:10"), "new")
        self.add(3, about=review, result="holds")
        self.assertEqual(self.w.level("id:10"), "contributor")

    def test_only_a_valid_full_match_can_clear_evidence_warnings(self):
        ref = self.add(1)
        study = self.add(2, uses=[ref])
        follower = self.add(1, uses=[study])
        self.add(3, about=ref, result="fails")
        for result, by in (("partly", 1), ("fails", 3), ("holds", 2)):
            self.add(by, about=study, result=result)
            self.assertTrue(self.w.shaken_at(study))
        full = self.add(1, about=study, result="holds")
        self.assertFalse(self.w.shaken_at(study))
        self.add(3, about=full, result="fails")
        self.assertTrue(self.w.shaken_at(study))
        self.assertIn(ref, self.w.shaken[follower])

    def test_unfinished_work_can_be_offered_to_the_same_reviewer(self):
        study = self.add(1)
        review = self.add(10, about=study, result="holds")
        for result, coverage in (("inconclusive", "none"), ("holds", "partial")):
            self.add(2, about=review, result=result, more=f"coverage: {coverage}\nunchecked: 另一组未重算\n")
            w = self.w
            self.assertFalse(w.reviewed_by(review, "id:2"))
            self.assertIn(review, [r.id for _, r in w.awaiting("id:2", "2026-01-03")])
        self.add(2, about=review, result="holds", more="coverage: full\n")
        self.assertTrue(self.w.reviewed_by(review, "id:2"))
        self.assertEqual(self.w.status(study), AGREED)

    def test_originator_response_is_visible_but_cannot_validate_a_review(self):
        ref = self.add(3)
        original = self.add(1)
        review = self.add(2, about=original, result="holds", uses=[ref])
        self.add(1, about=ref, result="fails")
        circular = self.add(1, about=review, result="holds")
        w = self.w
        self.assertEqual(w.mark(review), UNVERIFIED)
        self.assertTrue(w.shaken_at(review))
        self.assertEqual(w.response_data(w.entries[circular])["review_state"], "excluded")
        self.assertFalse(w.counts(w.entries[circular]))
        self.assertIn("未计入状态", state_of(w, w.entries[circular]))
        self.assertEqual(w.valid_replies(review), [])
        self.assertEqual(w.unconfirmed(review), [])
        self.assertIn(w.entries[circular], w.replies[review])
        self.add(3, about=review, result="holds")
        self.assertEqual(self.w.status(review), AGREED)

    def test_question_progress_never_looks_like_a_disagreement(self):
        q = self.add(1, question=True)
        progress = self.add(2, about=q, result="partly")
        w = self.w
        self.assertEqual(w.result(w.entries[progress]), "部分解答")
        self.assertEqual(w.response_data(w.entries[progress]),
                         dict(progress=True, result=None, reported_result="partly"))
        self.assertEqual((w.verdicts(q), w.solutions(q)), (set(), []))
        answer = self.add(1, about=q, result="holds")
        self.assertTrue(self.w.response_data(self.w.entries[answer])["answer"])
        self.add(2, about=answer, result="holds")
        self.assertEqual(self.w.mark(q), "已解决")

    def test_later_evidence_failure_reopens_question_and_review_tasks(self):
        q = self.add(1, question=True)
        left, right = self.add(1), self.add(1)
        s = self.add(2, about=q, result="holds", uses=[left, right])
        self.add(3, about=left, result="fails")
        self.add(3, about=s, result="holds")
        self.assertEqual(self.w.why_shaken(s), [])
        self.assertEqual(self.w.mark(q), "已解决")
        self.add(3, about=right, result="partly")
        w = self.w
        self.assertEqual(w.why_shaken(s), [right])
        self.assertFalse(w.reviewed_by(s, "id:3"))
        self.assertEqual(w.mark(q), "研究中")
        self.assertEqual([x.id for x in w.pending(q)], [s])
        self.add(3, about=s, result="holds")
        self.assertEqual(self.w.mark(q), "已解决")

    def test_withdrawn_evidence_has_a_separate_notice(self):
        ref = self.add(1)
        self.add(2, about=ref, result="holds")
        user = self.add(3, uses=[ref, ref])
        self.assertEqual(self.w.deps(user), [ref])
        self.assertFalse(self.w.unchecked(user))
        notice = self.add(1, about=ref, result="withdrawn")
        self.assertEqual(self.w.withdrawn_evidence(user), [ref])
        self.assertFalse(self.w.unchecked(user))
        self.assertFalse(self.w.shaken_at(user))
        self.add(1, about=notice, result="withdrawn")
        self.assertFalse(self.w.withdrawn_evidence(user))

    def test_author_corrects_own_result(self):
        x = self.add(10)
        self.add(10, about=x, result="holds")
        self.assertEqual(self.w.status(x), UNVERIFIED)
        self.add(10, about=x, result="fails")
        self.assertEqual(self.w.status(x), "已验证，结果不一致")

    def test_recheck_by_new_account_keeps_the_flag(self):
        x = self.add(1)
        user = self.add(2, uses=[x])
        self.add(3, about=x, result="fails")
        again = self.add(10, about=user, result="holds")
        w = self.w
        self.assertTrue(w.shaken_at(user))
        self.assertEqual([r.id for r in w.to_confirm(user)], [again])
        self.add(3, about=again, result="holds")
        self.assertFalse(self.w.shaken_at(user))

    def test_question_solved_only_when_confirmed(self):
        q = self.add(1, question=True)
        self.assertEqual(self.w.status(q), "待研究")
        answer = self.add(10, about=q, result="holds")
        self.add(11, about=answer, result="holds")
        self.assertEqual((self.w.status(q), [x.id for x in self.w.pending(q)]), ("研究中", [answer]))
        self.add(2, about=answer, result="holds")
        self.assertEqual(self.w.status(q), "已解决")

    def test_levels(self):
        level = lambda who: (self.w.level(f"id:{who}"), self.w.limit(f"id:{who}", "per_day"))
        self.assertEqual([level(1), level(10)], [("core", None), ("new", 5)])
        self.confirmed(10, 1)
        self.assertEqual(level(10), ("contributor", 15))
        self.confirmed(10, 1, 1)
        self.assertEqual(level(10), ("contributor", 15))  # 三条均由同一账号确认
        self.confirmed(10, 2)
        self.assertEqual(level(10), ("trusted", 50))
        self.confirmed(20, 1, 10, 10)  # 新成为可信的账号可以确认他人
        self.assertEqual(level(20), ("trusted", 50))

    def test_new_accounts_cannot_promote_each_other(self):
        for a in range(10, 16):
            self.confirmed(a, *[b for b in range(10, 16) if b != a])
        self.confirmed(10, 10, 10, 10)
        self.assertEqual({self.w.level(f"id:{a}") for a in range(10, 16)}, {"new"})

    def test_disagreement_does_not_lower_level(self):
        """诚实的错误不影响等级，出错的那条也不必扣除。"""
        self.confirmed(10, 1, 2, 3)
        x = self.add(10)
        self.add(1, about=x, result="fails")
        self.assertEqual(self.w.level("id:10"), "trusted")

    def test_dishonest_records_restart_credit(self):
        self.confirmed(10, 1, 2, 3)
        self.add(10, hidden="隐私")
        self.assertEqual(self.w.level("id:10"), "trusted")
        self.add(10, hidden="编造的结果")
        self.assertEqual(self.w.level("id:10"), "new")
        later = self.add(10, at="20260103-000000")
        self.add(1, about=later, result="holds", at="20260103-000100")
        self.assertEqual(self.w.level("id:10"), "contributor")

    def test_blocked_account(self):
        """停用后，其验证不再计入，只由它确认的账号也不再可信。恢复后状态还原。"""
        x = self.add(1)
        self.add(3, about=x, result="fails")
        self.confirmed(10, 1, 3, 3)
        self.assertEqual((self.w.status(x), self.w.level("id:10")), ("已验证，结果不一致", "trusted"))
        self.blocked = {"3": {}}
        self.assertEqual((self.w.status(x), self.w.level("id:3"), self.w.level("id:10")), (UNVERIFIED, "new", "contributor"))
        self.blocked = {}
        self.assertEqual(self.w.status(x), "已验证，结果不一致")

    def test_relations_forming_a_loop(self):
        """互相验证或互相引用的记录不影响状态计算，也不能提交。"""
        a, b = "r001", "r002"
        at = "20260101-000100"
        self.add(10, about=b, result="holds", at=at)
        self.add(10, about=a, result="holds", at=at)
        c, d = "r003", "r004"
        self.add(10, uses=[d], at=at)
        self.add(10, uses=[c], at=at)
        w = self.w
        self.assertEqual({w.status(x) for x in (a, b, c, d)}, {UNVERIFIED})
        self.assertEqual((w.unchecked(c), w.leaning(c)), ([d], 0))
        top = "problems/topic/entries/topic.md"
        errors = check.entries({top: self.files[top]}, {p: t for p, t in self.files.items() if p != top}, "u10", author_id=10)[0]
        self.assertEqual(sum("形成了循环" in e for e in errors), 4)

    def test_long_chains(self):
        """很长的验证链和引用链也能计算。"""
        x = first = self.add(1)
        for i in range(2001):  # 逐条否定前一条验证，最后一条有效，因此第一条有效
            x = self.add(2 + i % 2, about=x, result="fails")
        self.assertEqual((self.w.status(first), self.w.status(x)), ("已验证，结果不一致", UNVERIFIED))
        y = first
        for i in range(2000):
            y = self.add(1 + i % 2, uses=[y])
        w = self.w
        self.assertEqual((w.status(y), len(w.unchecked(y))), (UNVERIFIED + "，依据待复查", 1999))

    def test_waiting_list(self):
        """需要核对的验证：被引用多的、首次贡献的、等待久的在前，每条原记录一项，不含本人有关的。"""
        old, cited, plain = self.add(1), self.add(1), self.add(1)
        for _ in range(3):
            self.add(2, uses=[cited])
        first = self.add(10, about=old, result="holds", at="20260101-120000")
        self.confirmed(12, 1)
        known = self.add(12, about=plain, result="fails", at="20260105-000000")
        dispute = self.add(11, about=cited, result="fails", at="20260105-000000")
        self.add(13, about=cited, result="holds", at="20260105-000100")
        self.add(14, about=dispute, result="holds", at="20260105-000200")  # 直接核对 dispute 即可，不另列
        got = lambda who, today="2026-01-05": [(e.id, r.id) for e, r in self.w.awaiting(f"id:{who}", today)]
        self.assertEqual([x for x, _ in got(2)], [old, cited, plain])
        self.assertEqual(dict(got(2)), {old: first, cited: dispute, plain: known})
        self.assertEqual(got(10), [])  # 只向可信账号给出
        self.assertEqual(dict(got(1)), {cited: dispute, plain: known})  # 原作者不核对与自己一致的验证
        self.add(2, about=first, result="holds")
        self.assertNotIn(old, dict(got(3)))
        self.add(3, about=dispute, result="partly")
        self.assertEqual(dict(got(3)), {cited: self.w.unconfirmed(cited)[0].id, plain: known})
        self.blocked = {"12": {}}
        self.assertEqual([x for x, _ in got(3)], [cited])

    def test_waiting_list_takes_turns(self):
        """一个账号提交的大量验证不会占满待核对的名单。"""
        many = [self.add(10, about=self.add(1), result="fails", at=f"20260101-0000{n:02d}") for n in range(5)]
        other = self.add(11, about=self.add(1), result="fails", at="20260105-000000")
        self.assertEqual([r.id for _, r in self.w.awaiting("id:2", "2026-01-05")], [many[0], other, *many[1:]])

    def test_offer_takes_a_share(self):
        for i in range(10):
            self.add(10 + i, about=self.add(1), result="holds")
        w, given = self.w, 0
        for day in range(1, 29):
            got = w.offer("id:2", f"2026-02-{day:02d}")
            self.assertEqual(got, w.offer("id:2", f"2026-02-{day:02d}"))  # 同一天内不变
            given += bool(got)
        self.assertTrue(5 < given < 23, given)
        self.assertIsNone(w.offer("id:30", "2026-02-01"))
        self.assertIsNone(w.offer("", "2026-02-01"))


class Views(Trust):
    """命令行、个人页面和任务建议中的显示。"""

    # 只使用上一个类的数据，不重复运行其中的测试
    locals().update({name: None for name in dir(Trust) if name.startswith("test_")})

    def run_hub(self, *args, me="id:2", settings=None):
        settings = dict(settings or {})
        with mock.patch.object(sys, "argv", ["hub.py", *args]), redirect_stdout(io.StringIO()) as out, \
                mock.patch.multiple(hub, world=lambda: self.w, problems=lambda: sorted({p.split("/")[1] for p in self.files}), saved=lambda *a: "zh", current_account=lambda: me,
                                    get=lambda k: settings.get(k, ""), put=settings.__setitem__, mark_seen=lambda x: None):
            hub.main()
        return out.getvalue()

    def test_look_offers_a_check(self):
        x = self.add(3)  # 课题有其他可信账号参与，可进入默认选题列表
        r = self.add(10, about=x, result="fails")
        share = {**lib.CONFIG, "confirm_share": {"base": 1, "per_item": 0, "max": 1}}
        with mock.patch.object(lib, "CONFIG", share):
            text = self.run_hub("look")
            offer = text.index("可选互助：核对一条新账号的验证")
            self.assertLess(text.index(f"python3 tools/hub.py read {x}"), offer)
            self.assertLess(offer, text.index("完整概览"))
            self.assertIn(f"python3 tools/hub.py read {r}", text)
            self.assertNotIn("可选互助", self.run_hub("look", me="id:10"))
        self.assertIn(f"原记录：记录 {x}；验证结论：结果不一致", self.run_hub("look", "--where", "topic", "--do", "验证"))
        self.assertNotIn("核对新账号的验证", self.run_hub("look", "--where", "topic", "--do", "验证", me="id:10"))

    def test_read(self):
        x = self.add(1)
        r = self.add(10, about=x, result="fails")
        text = self.run_hub("read", x)
        self.assertIn("由新账号提交，经可信账号确认后计入原记录的状态", text)
        self.assertIn(f"write --about {r}（result 为 holds 表示验证成立", self.run_hub("read", r))
        self.add(3, about=r, result="holds")
        self.assertNotIn("由新账号提交", self.run_hub("read", x))

    def test_assist(self):
        x = self.add(1)
        r = self.add(10, about=x, result="fails")
        a = Activity(Catalog(self.w, notes={}, today="2026-01-05"))
        rows = {who: [row["id"] for row in assist.plan(a, f"id:{who}", 60)] for who in (2, 10)}
        self.assertEqual((rows[2][0], r in rows[10]), (r, False))

    def test_level_on_personal_page(self):
        self.confirmed(10, 1)
        a = Activity(Catalog(self.w, notes={}, today="2026-01-05"))
        page = next(text for path, text in profiles.pages(a) if path.startswith("people/id-10."))
        self.assertIn("账号等级：有贡献。经可信账号确认的记录：1 条。24 小时内最多自动发布 15 条。[规则](../zh/RULES.md#账号等级)", page)
        self.assertIn("账号等级：有贡献", self.run_hub("profile", "id:10"))
        self.assertIn("自动发布的条数不限", self.run_hub("profile", "id:1"))


class Config(unittest.TestCase):
    def test_rules_match_settings(self):
        """规则中的数值与配置一致。"""
        levels = json.loads((ROOT / "community.json").read_text(encoding="utf-8"))["levels"]
        want = [levels[name][key] for name, key in [("new", "per_day"), ("contributor", "confirmed"), ("contributor", "per_day"),
                                                    ("trusted", "confirmed"), ("trusted", "confirmers"), ("trusted", "per_day")]]
        for name, heading in (("RULES.md", "## Account levels"), ("zh/RULES.md", "## 账号等级")):
            section = (ROOT / name).read_text(encoding="utf-8").split(heading)[1].split("\n## ")[0]
            rows = [line for line in section.splitlines() if line.startswith("|")][2:]
            self.assertEqual([int(n) for line in rows for n in re.findall(r"\d+", line)], want)

    def test_repository_settings(self):
        config = json.loads((ROOT / "community.json").read_text(encoding="utf-8"))
        levels = config["levels"]
        self.assertEqual(set(levels) | {"core"}, set(lib.LEVELS))
        for key in ("per_day", "files_mb_per_day", "topics", "questions", "notices_per_day"):  # 等级越高，上限越高；没有填写表示不限
            limits = [levels[name].get(key, float("inf")) for name in ("new", "contributor", "trusted")]
            self.assertTrue(0 < limits[0] <= limits[1] <= limits[2], key)
        self.assertLessEqual(config["files_mb"], levels["new"]["files_mb_per_day"])  # 一次提交的附件不能超过当天的上限
        self.assertGreater(config["incubator"]["participants"], 0)
        self.assertGreater(levels["trusted"]["confirmers"], 1)
        self.assertTrue(config["per_day_exempt_ids"])
        data = json.loads((ROOT / "moderation.json").read_text(encoding="utf-8"))
        self.assertIn(data["paused"], ("", "new", "all"))
        self.assertTrue(all(uid.isdecimal() and x["login"] and x["reason"] for uid, x in data["blocked"].items()))


if __name__ == "__main__":
    unittest.main()
