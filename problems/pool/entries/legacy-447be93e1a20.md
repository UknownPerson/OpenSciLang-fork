---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-075026
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/9bcdffcbf0ac13cc9d5da65f43ba2d1220f412ed/contributions/turbine-e4fa8cb6537f/fowt-wake-blockage-kinematics-re-audit.json
paper: Dynamics of floating-wind-turbine wakes in a wind tunnel setup | https://doi.org/10.5194/wes-11-3401-2026
kind: 反例
---

# Fig. C1 |RE| denominator inversion, cross-DOF k_y artifact, blockage & TSR checks (Amaral et al. 2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-447be93e1a20/original.json) 中的 `draft.artifact`。

> Quantitative audit of Amaral et al. (2026, Wind Energy Science 11(9), 3401-3426; https://doi.org/10.5194/wes-11-3401-2026, CC BY 4.0; no corrigendum/erratum) plus cross-audit with Yan et al. (2025, Energies 18(11), 2865; https://doi.org/10.3390/en18112865) finds five verified internal contradictions and documents why the Atlas pre/post-rated power-curve probe does not directly apply (the LES isolates a single fixed near-rated operating point at U0=4 m s^-1, Omega_r=240 rpm, 0 deg pitch, laminar inflow, and one 8 s convergence window): (1) In Fig. C1 (p.

## 依据

- [Dynamics of floating-wind-turbine wakes in a wind tunnel setup](https://doi.org/10.5194/wes-11-3401-2026)
- [原投稿 #813](https://github.com/Ephemeral6/OpenSciLang/pull/813) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/9bcdffcbf0ac13cc9d5da65f43ba2d1220f412ed/contributions/turbine-e4fa8cb6537f/fowt-wake-blockage-kinematics-re-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
