---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-171658
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/rattle-snell-kernel.json
paper: R. Descartes · La Dioptrique | https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29
kind: 提案
---

# 折射定律的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8ec4d7ef48ac/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/snell/ 中完成 Descartes 折射半弦律（Featured #24, snell-model）的 Rattle/AnTT 零公理形式化、实机编译验证与五组语义负对照。规格 specs/Lib.antt 给出防作弊的纯存在性有理半弦规格 SnellExistsRat（存在 h2 ∈ [0, R] 满足 n1·h1 = n2·h2）、正弦比规格 SnellTransmitsRat、清分母规格 SnellTransmitsNat、全反射规格 TotalInternalReflectionRat 及防截断有理输出规格 ExactRefractedPair；proofs/Lib.antt 在零公理下证明三层可解性等价、临界掠射精确边界及 +1 跃入全反射、全反射必为密入疏（n2 &lt; n1）、光路可逆性、法向入射不变性与 u8→u16 溢出界。在固定提交 anthropics/rattle@3237c1496bb7566637d2bacf51c67d8c984d4e56（编译器 SHA-256 f33002fb...，Bazel 9.3.1）上，正向构建两次均以退出码 0 通过，全部 5 个语义负对照均在 RattleTheorem 阶段精确失败于预期证明义务（status = review_required，退出码 2，完整脱敏证据存 evidence/rattle/snell-classics/）。

## 依据

- [R. Descartes · La Dioptrique](https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29)
- [原投稿 #302](https://github.com/Ephemeral6/OpenSciLang/pull/302) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/rattle-snell-kernel.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
