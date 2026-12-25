---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-151707
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-fd978282e0ea/rom-units-rews-profit-audit.json
paper: Adaptive economic wind turbine control | https://doi.org/10.5194/wes-11-1989-2026
kind: 反例
---

# 风机降阶模型的单位、转子等效风速与收益计算

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d0e55e9efb8c/original.json) 中的 `draft.artifact`。

> Quantitative audit of Anand & Bottasso (2026, Wind Energy Science 11, 1989-2008; https://doi.org/10.5194/wes-11-1989-2026, CC BY 4.0) finds four independent internal contradictions in the published version of record (no corrigendum or erratum found): (1) the REWS aerodynamic torque estimator Eq. (20) (p. 1996) adds power P_gen [W] to torque J_r*omega_dot [N*m] and divides by omega [rad s^-1], yielding an inertial term in N*m*s scaled by 1/omega (+38.39% at 0.7226 rad s^-1, -21.08% at 1.2671 rad s^-1), and omits eta_gen = 0.944 (steady-state -5.60% bias vs Eqs. 2 and 9); (2) Table 1 (p. 1997) prints s_4 = 1.947e4 with dimensionally impossible unit kg m^-2 (Eq.

## 依据

- [Adaptive economic wind turbine control](https://doi.org/10.5194/wes-11-1989-2026)
- [原投稿 #606](https://github.com/Ephemeral6/OpenSciLang/pull/606) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-fd978282e0ea/rom-units-rews-profit-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
