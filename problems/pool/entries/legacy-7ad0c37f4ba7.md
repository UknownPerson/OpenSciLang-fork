---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-173701
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dc58e0d660970688a0a99dab6af028d1c106ed9a/contributions/kepler-model/kepler-astrophysical-and-kernel-counterexamples.json
paper: J. Kepler · Harmonices Mundi | https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up
kind: 反例
---

# Multi-regime astrophysical & kernel/kepler(+_io) counterexample audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7ad0c37f4ba7/original.json) 中的 `draft.artifact`。

> Multi-regime astrophysical and formal-kernel counterexample audit for Kepler's Third Law (T^2/a^3 = const) and the integer-box Rattle/AnTT contracts in kernel/kepler and kernel/kepler_io (audited at HEAD dea53ea7; rattle_build_executed: false). Strictly non-duplicating relative to the four existing kepler-model records and tests/test_science_tolerance.py: (1) Exact two-body finite-mass breach thresholds against kernel/kepler (0.50%: q &gt; 1/199 fwd, 1/200 rev) and kernel/kepler_io (1.00%: q &gt;

## 依据

- [J. Kepler · Harmonices Mundi](https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up)
- [原投稿 #679](https://github.com/Ephemeral6/OpenSciLang/pull/679) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dc58e0d660970688a0a99dab6af028d1c106ed9a/contributions/kepler-model/kepler-astrophysical-and-kernel-counterexamples.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：检查实测约 0.947% 的偏差与理想二体模型的区别。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
