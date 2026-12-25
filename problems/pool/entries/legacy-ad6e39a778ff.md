---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-171415
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/8c38d07546a92d0269aab4cc27eae70b26949884/contributions/kernel-vacuity-attack/cross-kernel-vacuity-and-audit-gaps.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# Cross-kernel spec vacuity witnesses (V1–V5), requires/tuple census & audit.py blind spots

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ad6e39a778ff/original.json) 中的 `draft.artifact`。

> Cross-kernel formal vacuity, spec-soundness, and audit-blind-spot counterexample audit across all 31 OpenSciLang kernel packages at HEAD dea53ea7 (Refs #28; strictly non-duplicating the 3 prior kernel-vacuity-attack notes and prior per-kernel audits; rattle_build_executed: false). Exhibits 5 new live spec-level co-mutation vacuity counterexamples: (V1) voltage(i,r)=2*r and (i^2-i)*r bypass both root kernel/ and kernel/machine/ (circuit14) while still rejecting negative_control.py and both verify_machine.py controls (16,711,425 and 16,645,890 mismatches on u8^3; caught only by kernel/runtime/specs/Lib.antt:13);

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #674](https://github.com/Ephemeral6/OpenSciLang/pull/674) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/8c38d07546a92d0269aab4cc27eae70b26949884/contributions/kernel-vacuity-attack/cross-kernel-vacuity-and-audit-gaps.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：区分静态分析、文件摘要检查和编译验证。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
