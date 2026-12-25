---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-222135
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/855bd3de826042091cc05141b717f38bcbcbff08/contributions/cloud-cbfebc1d3202/icon-crh-budget-units-and-microphysics-audit.json
paper: How does cloud-radiative heating over the North Atlantic change with grid spacing, convective parameterization, and microphysics scheme in ICON version 2.1.00? | https://doi.org/10.5194/gmd-16-3535-2023
kind: 反例
---

# Audit CRH budget double-counting, 3-day subsetting, unit errors, and microphysics Eqs. (4)-(12) in Sullivan et al. (2023)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8a130eda731d/original.json) 中的 `draft.artifact`。

> Independent primary-source code, HDF5/NetCDF-4 archive, and published-PDF audit of Sullivan et al. (Geosci. Model Dev., 16, 3535–3551, 2023, https://doi.org/10.5194/gmd-16-3535-2023; Zenodo code 10.5281/zenodo.7847650, data 10.5281/zenodo.7236564; no corrigendum in Crossref or on Copernicus). Eight verified counterexamples span radiative budgets, unit conversions, subsetting, cloud-class labeling, and microphysics equations, alongside verified passing controls and an explicit downward-positive flux-sign contract: (CE1) Fig. 4 (pp.

## 依据

- [How does cloud-radiative heating over the North Atlantic change with grid spacing, convective parameterization, and microphysics scheme in ICON version 2.1.00?](https://doi.org/10.5194/gmd-16-3535-2023)
- [原投稿 #727](https://github.com/Ephemeral6/OpenSciLang/pull/727) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/855bd3de826042091cc05141b717f38bcbcbff08/contributions/cloud-cbfebc1d3202/icon-crh-budget-units-and-microphysics-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
