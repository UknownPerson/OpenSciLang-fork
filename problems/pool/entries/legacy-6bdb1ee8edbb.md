---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-182754
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/coulomb-source/rattle-coulomb-kernel.json
paper: C.-A. Coulomb · Premier Mémoire sur l'Électricité et le Magnétisme | https://archive.org/details/mmoiressurllectr00coul
kind: 提案
---

# 库仑扭秤反平方关系的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-6bdb1ee8edbb/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/coulomb/ 中完成库仑静电反平方扭秤定律 τ2 = τ1·(d1/d2)²（Featured #25, coulomb-source）的 Rattle/AnTT 零公理形式化、实机编译验证与五组语义负对照。规格 specs/Lib.antt 直接在 native.Rat (ℚ) 中写出防作弊的精确反平方定律 CoulombExactRat（nat τ2 ≡ nat τ1 * ((d1 // d2) * (d1 // d2))，不预先抄写清分母乘积 τ1·d1² = τ2·d2²）与双边相对容差 CoulombWithinTolRat（|τ2 − τ2_pred| ≤ τ2_pred / 20 = 5.0%，不抄写常数 19/21）；proofs/Lib.antt 在零公理下证明严格正域下的清分母与双边 abs 等价、零距离与零扭转空真拒斥、对称性与三试验传递性、严格反平方单调双蕴含（d2 &lt; d1 ↔ τ1 &lt; τ2）、安全 u32 盒（τ ≤ 4000, d ≤ 1000 ⇒ τ·d² ≤ 4,000,000,000 &lt; 2^32 − 1，配 (5000,1000) 溢出见证）与全 u16×u16 安全 u64 界（21·65535³ = 5,910,703,932,112,875 &lt; 2^64 − 1），并给出库仑 1785 原文 pp.

## 依据

- [C.-A. Coulomb · Premier Mémoire sur l'Électricité et le Magnétisme](https://archive.org/details/mmoiressurllectr00coul)
- [原投稿 #334](https://github.com/Ephemeral6/OpenSciLang/pull/334) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/coulomb-source/rattle-coulomb-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
