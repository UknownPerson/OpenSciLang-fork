---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-010416
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1b11da507a7d67327e6f516b1783dd8132a7d89c/contributions/ocean-a57f7363aa72/nemo4-bulk-flux-z0-cap-warm-layer-gustiness-audit.json
paper: The bulk parameterizations of turbulent air–sea fluxes in NEMO4: the origin of sea surface temperature differences in a global model study | https://doi.org/10.5194/gmd-15-6873-2022
kind: 反例
---

# Audit of Bonino et al. (2022) NEMO4 bulk fluxes: ECMWF z0&lt;=1mm cap & Cen^2 bug, 10x/4x/Pacific warm-layer bugs, CdNC_CeEC_NS gustiness leakage & Yao-Shi (2026) comparison

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f5ce607196e0/original.json) 中的 `draft.artifact`。

> Primary-source Fortran code, bulk-physics, and cross-paper forensic audit of G. Bonino et al. (Geosci. Model Dev. 15, 6873-6889, 2022, doi:10.5194/gmd-15-6873-2022; Zenodo 10.5281/zenodo.6258085; CC BY 4.0; no published corrigendum), paired with compare source Yao & Shi (Sensors 26, 4665, 2026, doi:10.3390/s26154665). Passing controls confirm Eqs. (1a-1d) sign/unit closure in sbcblk_phy.F90 (&lt;1e-12), equatorial lateral viscosity/diffusivity in namelist_cfg (1.78e11 m4/s vs 1.8e11; 291 vs 300 m2/s), uncapped Fig. 1(b-c) drag crossovers (4.57, 7.21, 13.53 m/s), and neutral psi continuity.

## 依据

- [The bulk parameterizations of turbulent air–sea fluxes in NEMO4: the origin of sea surface temperature differences in a global model study](https://doi.org/10.5194/gmd-15-6873-2022)
- [原投稿 #754](https://github.com/Ephemeral6/OpenSciLang/pull/754) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1b11da507a7d67327e6f516b1783dd8132a7d89c/contributions/ocean-a57f7363aa72/nemo4-bulk-flux-z0-cap-warm-layer-gustiness-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
