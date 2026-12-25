---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-043932
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/809a29dd5d158e4832d9b2d7d9c5a47b6c59a1dc/contributions/boltzmann-d7e7b887a3e4/eq4-mass-loss-tables-code-audit.json
paper: Evaluation of the lattice Boltzmann method for wind modelling in complex terrain | https://doi.org/10.5194/wes-5-1507-2020
kind: 反例
---

# LBM Eq. (4) mass loss, Tables 2–3 contradictions, and Zenodo code bugs (Schubiger et al. 2020)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c2d096867e2a/original.json) 中的 `draft.artifact`。

> Quantitative audit of Schubiger, Barber & Nordborg (2020, Wind Energy Science 5, 1507-1519; https://doi.org/10.5194/wes-5-1507-2020, CC BY 4.0; no corrigendum or erratum found) identifies four independent groups of mathematical, tabular, and archived-code contradictions, and supplies a corrected exact-integer single-cell LBM BGK collision contract: (1) Eq. (4) (p. 1509) writes ((c_i . u)/(2 c_s^2))^2 = (c_i . u)^2 / (4 c_s^4) instead of (c_i . u)^2 / (2 c_s^4), breaking exact zeroth-moment (mass) conservation in the split collision step Eq. (7) (rho* = rho*(1 - Ma^2/(4*tau));

## 依据

- [Evaluation of the lattice Boltzmann method for wind modelling in complex terrain](https://doi.org/10.5194/wes-5-1507-2020)
- [原投稿 #788](https://github.com/Ephemeral6/OpenSciLang/pull/788) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/809a29dd5d158e4832d9b2d7d9c5a47b6c59a1dc/contributions/boltzmann-d7e7b887a3e4/eq4-mass-loss-tables-code-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
