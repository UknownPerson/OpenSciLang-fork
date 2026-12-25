---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-202634
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/668734dcaec0250bafd446784a801fc657d92797/contributions/series-proof/obligations-mutation-bitwidth-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# Formal obligations reconciliation, bit-width/chain overflow atlas, negative-control gap, and missing algebraic laws for `series`

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-665a0d156ad9/original.json) 中的 `draft.artifact`。

> Formal proof-obligation, mutation, and bit-width counterexample audit of `kernel/src/lib.rt::series` (Featured Issue #4, OpenSciLang HEAD `dea53ea7`, kernel baseline `4a5de782`, Rattle pin `3237c149`; `rattle_build_executed: false`). (1) Reconciles stale pre-build claims in `obligations-draft.json`, `series-goals.json`, and `upstream-lemma-audit.json` against 5 archived library receipts and `circuit14/diagnostics/D0.txt`, confirming 4 exact `series` obligations (`cast-result`, `cast-result-2`, `overflow_add-result`, `returns`), `&lt;

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #709](https://github.com/Ephemeral6/OpenSciLang/pull/709) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/668734dcaec0250bafd446784a801fc657d92797/contributions/series-proof/obligations-mutation-bitwidth-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
