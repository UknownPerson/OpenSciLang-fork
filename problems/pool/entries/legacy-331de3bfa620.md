---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-214830
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/5cf167febb93c3c8e1b3b35166b49e83352707a2/contributions/cloud-d788cefc78c2/cyclone-crh-mass-weight-and-grid-audit.json
paper: Uncertainties in cloud-radiative heating within an idealized extratropical cyclone | https://doi.org/10.5194/acp-24-4751-2024
kind: 反例
---

# Audit reversed mass weights, NWP tile misregistration, and Eq. (4) vs Eq. (2) in Keshtgar et al. (2024)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-331de3bfa620/original.json) 中的 `draft.artifact`。

> In Keshtgar et al. (2024, Atmos. Chem. Phys. 24, 4751-4769) and its Zenodo archive (10.5281/zenodo.10807815), Figs. 10-12 compute 'mass-weighted vertical averages' via reversed density finite differences dp = (rho[k+1]-rho[k-1])[::-1] even though archived rho_mean_icon_dom01..04 is already bottom-to-top (1.22-1.29 kg m^-3 at 0.01 km down to 0.036-0.039 kg m^-3 at 25.44 km). Across 0-12 km, this assigns 0.44x-0.53x true mass weight to 0-2 km and 1.77x-2.06x to 10-12 km, reversing two flagship Fig. 12 dominance claims verified in both Zenodo vectors and published ACP PDF p.

## 依据

- [Uncertainties in cloud-radiative heating within an idealized extratropical cyclone](https://doi.org/10.5194/acp-24-4751-2024)
- [原投稿 #722](https://github.com/Ephemeral6/OpenSciLang/pull/722) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/5cf167febb93c3c8e1b3b35166b49e83352707a2/contributions/cloud-d788cefc78c2/cyclone-crh-mass-weight-and-grid-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
