---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-184853
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/rattle-cooling-kernel.json
paper: I. Newton · Scala graduum caloris | https://archive.org/details/philtrans07084697
kind: 提案
---

# 牛顿冷却定律的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-acffad3fd08d/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/cooling/ 中完成牛顿 1701 冷却定律（Scala graduum caloris, Phil. Trans. 22, pp. 824–829；Featured #27, cooling-attack）的几何衰减、线性衰减与高温辐射超线性偏离三态判别器的 Rattle/AnTT 零公理形式化、实机编译验证与六组语义负对照。规格 specs/Lib.antt 在 native.Rat (ℚ) 中以防作弊方式直接写出严格正递减过热量（0 &lt; d2 &lt; d1 &lt; d0）上的比值判据：GeometricDecayRat（(d1 // d0) ≡ (d2 // d1)）、高温辐射超线性 RadiativeSuperLinearRat（(d1 // d0) &lt;ℚ (d2 // d1)，高温首段相对降温更快、留存率更低，等比反推 d1²/d2 &lt; d0 必然低估高温）与亚几何 SubGeometricRat（(d2 // d1) &lt;ℚ (d1 // d0)），不预先抄写清分母乘积 d1² 与 d0·d2；同时形式化扣除环境温度的 GeometricAboveAmbientRat（消除 Error B 温标依赖）与 Stefan–Boltzmann 辐射因子 (T²+Ta²)(T+Ta)。proofs/Lib.antt 在零公理下证明三态有理—自然数等价、完备三分律与两两互斥、严格 AM–GM 分离定理（任意严格正递减线性三元组满足 4·d0·d2 &lt;

## 依据

- [I. Newton · Scala graduum caloris](https://archive.org/details/philtrans07084697)
- [原投稿 #341](https://github.com/Ephemeral6/OpenSciLang/pull/341) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/rattle-cooling-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
