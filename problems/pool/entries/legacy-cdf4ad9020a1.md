---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-190252
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/c2d7fec9c968ff2c4c509289a0200276fad12ad3/contributions/series-model/zero-shunt-boundaries-and-kernel-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# Zero-shunt breakdown regimes (AC, thermal/magnetic, RF line, contact/diode) and kernel contract audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cdf4ad9020a1/original.json) 中的 `draft.artifact`。

> Strictly non-duplicating counterexample audit for series-model (Issue #2): even with zero midpoint shunt and a strictly single-loop topology, scalar resistance addition series(r1, r2) = r1 + r2 breaks down across four distinct physical regimes, alongside four formal contract defects in kernel/src/lib.rt at HEAD dea53ea7. (1) Zero-shunt AC phase cancellation: Z1 = 5+12j, Z2 = 5-12j (|Z1|=|Z2|=13 Ω) yields exact |Z_tot| = 10 Ω vs series(13, 13) = 26 Ω (2.6x error); high-Q RLC (R1=R2=5 Ω, X_L=-X_C=1000 Ω) collapses 200.0025x while amplifying internal voltage 100x above supply.

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #694](https://github.com/Ephemeral6/OpenSciLang/pull/694) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/c2d7fec9c968ff2c4c509289a0200276fad12ad3/contributions/series-model/zero-shunt-boundaries-and-kernel-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
