---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-163935
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/adf60826eaaab00fb8f19a107081fd1128abefdf/contributions/glacier-c1ee43101df4/sedongpu-rheology-yield-iken-audit.json
paper: Numerical modeling of ice detachment tipping processes: insights from the Sedongpu Glacier, southeastern Tibetan Plateau | https://doi.org/10.5194/tc-19-4487-2025
kind: 反例
---

# Audit Sedongpu detachment rheology, yield-weakening units, and Iken-bound claims

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-1b1afc9850d8/original.json) 中的 `draft.artifact`。

> Primary-source equation, figure, and archived-code audit of Zhang et al. (The Cryosphere, 19, 4487–4498, 2025; CC BY 4.0 VoR, no corrigendum) establishes five quantitative physics, dimensional, and figure-vs-text contradictions in the Sedongpu Glacier detachment model: (1) Plastic weakening (Eq. 12 p. 4491, Table 1 p. 4492, Sect. 5.2 p. 4493): Eq. (12) with τ_c = 5 × 10⁶ Pa and dimensionless ε_c = 0.1 gives τ_y(ε_p = 0) = 5000 kPa (contradicting Sect. 5.2's 300–500 kPa initial yield strength), and Glen's law (Eqs. 3, 5) gives ε̇_e = A σ_e³ = 2.52 × 10⁻⁷ s⁻¹ (7.95 yr⁻¹) at 430 kPa, requiring 4.59 d (not 1 s) to accumulate ε_c = 0.1;

## 依据

- [Numerical modeling of ice detachment tipping processes: insights from the Sedongpu Glacier, southeastern Tibetan Plateau](https://doi.org/10.5194/tc-19-4487-2025)
- [原投稿 #668](https://github.com/Ephemeral6/OpenSciLang/pull/668) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/adf60826eaaab00fb8f19a107081fd1128abefdf/contributions/glacier-c1ee43101df4/sedongpu-rheology-yield-iken-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
