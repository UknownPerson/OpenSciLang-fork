---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-214851
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/2e245b168fa914d5f92123617969fc73780573ba/contributions/parallel-model/zero-busbar-regimes-and-parallel-kernel-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# Zero-busbar counterexamples, rounding/IEEE-754 non-associativity, and kernel/parallel audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-bfd5a06ebd17/original.json) 中的 `draft.artifact`。

> Even with zero busbar resistance and identical node voltage (V1 = V2 = V), the ideal DC harmonic parallel-resistance law R_p = R1*R2/(R1+R2) &lt; min(R1, R2) breaks down quantitatively across four distinct zero-busbar physical/arithmetic regimes, and line-accurate auditing of kernel/parallel/ (HEAD dea53ea7) exposes unreduced GCD blowup, tuple non-canonicity, and spec/mutant gaps. (1) AC parallel antiresonance: symmetric Z = R +- jX violates |Z_par| &lt; min(|Z1|, |Z2|) whenever Q = X/R &gt;

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #724](https://github.com/Ephemeral6/OpenSciLang/pull/724) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/2e245b168fa914d5f92123617969fc73780573ba/contributions/parallel-model/zero-busbar-regimes-and-parallel-kernel-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
