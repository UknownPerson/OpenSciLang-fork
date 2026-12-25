---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-172448
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/parallel-model/rattle-parallel-kernel.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 并联电阻公式的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f8f73423ead5/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/parallel/ 中完成并联电阻（Featured #20, parallel-model）与同构串联胡克弹簧（Featured #19, spring-compose）调和求和律 1/R = 1/R1 + 1/R2 的 Rattle/AnTT 零公理形式化、实机编译验证与四组语义负对照。规格 specs/Lib.antt 直接在 native.Rat (ℚ) 中以未化简倒数和定义 OpenStax §10.2 式 10.3（harmonic_eq_rat = inv(inv r1 + inv r2) 与 ReciprocalLawRat），proofs/Lib.antt 在零公理下证明倒数和等价于 (r1·r2)/(r1+r2)、严格单调性 R &lt; min(R1, R2)、交换律、三支路结合律及显式三支路公式、串并联分离 AM-HM 不等式 4·Rp ≤ Rs、整数不封闭形式见证 (1, 1) → 1/2 ≠ nat n、单短路吸收与双短路 (0, 0) 排除，以及 u16/u32 精确防溢出界（I·r1·r2 ≤ 16,581,375 &lt; 2^32）。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #304](https://github.com/Ephemeral6/OpenSciLang/pull/304) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/parallel-model/rattle-parallel-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
