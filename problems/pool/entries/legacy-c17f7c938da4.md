---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-001512
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/33f002c4cccb8907a72eb136059d05816f8b7204/contributions/fracture-2e4d7323ba37/ice-cutting-lee-shaffer-domain-torque-size-effect-audit.json
paper: Research into mechanical modeling based on characteristics of the fracture mechanics of ice cutting for scientific drilling in polar regions | https://doi.org/10.5194/tc-18-3351-2024
kind: 反例
---

# Audit of Lv et al. (2024) polar ice-cutting fracture model: Eq. (12) pi/4 pole & sign error, missing N=3 in Eq. (13) (p=2.1e-9), Fig. 12-13 swaps/rake inversion & LEFM size effect

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c17f7c938da4/original.json) 中的 `draft.artifact`。

> Forensic mechanical-modeling, torque-reduction, and cross-figure audit of X. Lv et al. (The Cryosphere 18, 3351-3362, 2024, doi:10.5194/tc-18-3351-2024; CC BY 4.0; no corrigendum). Passing controls confirm Eq. (1) dimensional consistency, Eq. (11)-&gt;(12) algebra on alpha in (-pi/2, pi/4) (&lt;1e-13), annular mean radius rA = 42.5 mm for uniform line load, and lossless PNG repeatability between Figs. 10 & 11 (26 shared points, median 0.16 N; all three printed landmarks reproduced within &lt;=0.42 N). Six verified counterexamples (C1-C6): (C1) Eq. (12) Fc = 2*tau*hD*bD/(1 - tan(beta - gamma0)) is claimed twice (p.

## 依据

- [Research into mechanical modeling based on characteristics of the fracture mechanics of ice cutting for scientific drilling in polar regions](https://doi.org/10.5194/tc-18-3351-2024)
- [原投稿 #749](https://github.com/Ephemeral6/OpenSciLang/pull/749) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/33f002c4cccb8907a72eb136059d05816f8b7204/contributions/fracture-2e4d7323ba37/ice-cutting-lee-shaffer-domain-torque-size-effect-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：扭矩换算的概率判断依赖独立性与精度假设。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
