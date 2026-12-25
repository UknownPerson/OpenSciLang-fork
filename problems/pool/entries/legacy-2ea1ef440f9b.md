---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-163949
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/f85cd8351444186903674df930cdbca87197da4b/contributions/velocity-attack/fizeau-gyrogroup-curved-spacetime-and-kernel-audit.json
paper: A. Einstein · On the Electrodynamics of Moving Bodies | https://en.wikisource.org/wiki/On_the_Electrodynamics_of_Moving_Bodies
kind: 反例
---

# Fizeau drag, 3D gyrogroup, curved-spacetime & kernel audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2ea1ef440f9b/original.json) 中的 `draft.artifact`。

> Multi-regime counterexample audit of Einstein (1905/1920 §5) velocity addition, fixed-point arithmetic, and kernel/velocity/ + kernel/velocity_io/ (Refs #9, rattle_build_executed = false): Fizeau moving-water drag breaks Galilean shift by +128.57% (+9/7) even at v = 10 m/s (beta = 3.34e-8) while passing |G-E|&lt;=E/1000, and water dispersion (Na-D 589.3 nm) shifts drag +3.14% past non-dispersive §5; 3D non-collinear composition yields exact SO(3, Q) Thomas-Wigner matrices (Pythagorean (12,35,37) and oblique (24,143,145)), exposes an accidental-associativity trap on mutually orthogonal triples (6 vectors, 1 speed) vs.

## 依据

- [A. Einstein · On the Electrodynamics of Moving Bodies](https://en.wikisource.org/wiki/On_the_Electrodynamics_of_Moving_Bodies)
- [原投稿 #669](https://github.com/Ephemeral6/OpenSciLang/pull/669) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/f85cd8351444186903674df930cdbca87197da4b/contributions/velocity-attack/fizeau-gyrogroup-curved-spacetime-and-kernel-audit.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
