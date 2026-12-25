---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-193228
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d5f4952ea96b01ca6cb7e92c0925b454da4c1f74/contributions/circuit-compose/composition-boundaries-and-kernel-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# Composition-level counterexamples (quantization, loading, thermal, transient, kernel audit)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f887be0e03f5/original.json) 中的 `draft.artifact`。

> Five non-duplicating composition-level counterexamples for `circuit(i, r1, r2) = voltage(i, series(r1, r2))` versus `circuit_split(i, r1, r2) = voltage(i, r1) + voltage(i, r2)` (Featured Issue #5, `source: "resistors"`), plus a line-accurate audit of `kernel/` at `HEAD dea53ea7`.

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #699](https://github.com/Ephemeral6/OpenSciLang/pull/699) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d5f4952ea96b01ca6cb7e92c0925b454da4c1f74/contributions/circuit-compose/composition-boundaries-and-kernel-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
