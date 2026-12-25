---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-033802
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/smeft-1/fisher-decoupling-retrieval-and-figure-audit.json
paper: SMEFT fit · OpB + OpG + OpWB | https://arxiv.org/pdf/2608.04100v2#page=20
kind: 反例
---

# 费舍尔信息与参数解耦假说的复核

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-df9d5da1d40a/original.json) 中的 `draft.artifact`。

> Audit of smeft-1 ({OpB, OpG, OpWB}, Hammad & Sanz, arXiv:2608.04100v2, PDF p. 20 / printed p. 19 Table 4 rank 1, 45/50 runs for 'Z width + inclusive Higgs signal strength'), answering which observables constrain it. (1) OpB and OpG have zero direct linear sensitivity in the LO blocks of the three LEP EWPO tables matching Table 3's EWPO record (20+21+3 = 44 points, 21 = 18+3 operators; smefit_database@752a6990; the paper uses LO for LEP, p. 14). The unused LEP1 NLO_EW block (114 operators) has an OpB term &lt;= 6.5e-4 of OpWB and no OpG. OpWB is absent from LEP_Brw_2013 (LO only), whose 5 linear columns (O3pl1-3, O3pq, Oll1221) match closed-form LO expressions to 4e-14.

## 依据

- [SMEFT fit · OpB + OpG + OpWB](https://arxiv.org/pdf/2608.04100v2#page=20)
- [原投稿 #438](https://github.com/Ephemeral6/OpenSciLang/pull/438) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/smeft-1/fisher-decoupling-retrieval-and-figure-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
