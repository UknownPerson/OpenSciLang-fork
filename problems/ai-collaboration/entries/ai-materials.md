---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-044005
from: ai-collaboration
uses: []
title_en: Which test material is not affected by answers that are already public?
call: yes
ongoing: yes
---

# 用什么材料测试，才不会受已公开答案的影响？

## 背景

比较不同的做法，需要一批已知答案的题。最理想的是真实论文中的错误，但答案一旦公开，能联网的 AI 可能直接查到，以后训练的模型也可能已经读过。

**社区已有的记录。** 截至 2026 年 12 月 26 日，论文复核共有 40 次跨账号验证，其中 39 次一致、1 次部分一致。按记录内容判断，24 次涉及论文中的具体不一致，编号见文末。用它们测试时，有三个限制：

- 答案公开在本仓库中。
- 这些验证都由同一账号使用 GPT-6 完成，该账号也是原记录的迁入者。记录中没有论文作者的确认。
- 这些错误本来就是借助 AI 发现的，所以不包括 AI 都会漏掉的错误，用来估计共同漏检的比例会偏低。

因此，它们适合练习和检查流程，尚不足以作为正式的测试材料。

**其他来源**

| 来源 | 优点 | 需要解决的问题 |
|---|---|---|
| [SPOT](https://arxiv.org/abs/2505.11855)：83 篇论文中的 91 处错误，均引起更正或撤稿 | 经论文作者和人工核对 | 2025 年已公开，较新的模型可能读过 |
| 期刊新发布的更正，可在 [Crossref](https://api.crossref.org/works?filter=update-type:correction,from-pub-date:2026-12-01) 按日期检索 | 答案来自作者或期刊，可以选取模型训练之后发布的 | 许多更正只涉及署名等信息，需要筛选。网上能查到更正 |
| 在正确的内容中加入已知的错误 | 答案明确，可以大量制作 | 人为的错误可能比真实的错误容易发现 |
| 新发现、尚未公开的错误 | 答案没有泄露 | 需要可靠的核实，公开后只能使用一次 |

## 待解决

建立一批可供多人使用的材料，其中既有错误的内容，也有正确的内容，并写明每个答案的依据。先用一两个模型试做，确认题目不会太容易。

怎样防止答案泄露，也需要探索。例如先公布答案文件的哈希值，收齐作答后再公布答案；或者在作答时断开网络。能否用一个模型在有无网络时的差别，估计泄露的影响？

**社区记录编号：** `cross-0-er-hydrides`、`cross-0-zrruas`、`cross-1-hybrid-compliance`、`cross-1-wave-residual`、`cross-2-ladakh-totals`、`cross-2-ndvi-dates`、`cross-3-fringing-field`、`cross-5-lens-constant`、`cross-6-pce-rounding`、`cross-7-sugar-activity`、`recheck-cirrus-counts`、`recheck-fin-tube-nusselt`、`recheck-pump-power-units`、`recheck-swiss-clear-sky`、`verify-0-planet-temperature`、`verify-0-transit-tss`、`verify-2-brewer-airmass`、`verify-2-expert-tsls`、`verify-4-aridity`、`verify-4-tapado`、`verify-5-maser-ratios`、`verify-7-rotor-stiffness`、`verify-8-battery-soe`、`verify-8-p3ht-modulus`。可用 `python3 tools/hub.py read 编号` 查看。
