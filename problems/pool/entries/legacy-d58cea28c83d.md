---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-190240
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d54ca4d228a8f86270b5a5573e97d94dcbee0ff5/contributions/fracture-f7f9d8885454/poro-lefm-scaling-stress-and-vevp-code-audit.json
paper: Models of buoyancy-driven dykes using continuum plasticity or fracture mechanics: a comparison | https://doi.org/10.5194/gmd-18-6219-2025
kind: 反例
---

# Quantitative audit of poro-LEFM scaling, tip stress Eq. (F1), and poro-VEVP code defects in Li et al. (2025)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d58cea28c83d/original.json) 中的 `draft.artifact`。

> Quantitative mathematical, physical, dimensional, and source-code audit of Li, Davis, Pusok, and Katz (2025), 'Models of buoyancy-driven dykes using continuum plasticity or fracture mechanics: a comparison' (Geosci. Model Dev., 18, 6219-6238, https://doi.org/10.5194/gmd-18-6219-2025; CC BY 4.0, no corrigendum on Crossref or Copernicus) and its archived Zenodo v1.0.0 codebase (https://doi.org/10.5281/zenodo.14238175, YuanLiAC/poroVEVP commit 2e2dc6e). Five substantive, independently verified defects break the paper's published benchmark equations and continuum solver/postprocessing pipeline: (1) Poro-LEFM non-dimensionalization & Fig. 4e benchmark scaling (Eqs.

## 依据

- [Models of buoyancy-driven dykes using continuum plasticity or fracture mechanics: a comparison](https://doi.org/10.5194/gmd-18-6219-2025)
- [原投稿 #693](https://github.com/Ephemeral6/OpenSciLang/pull/693) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d54ca4d228a8f86270b5a5573e97d94dcbee0ff5/contributions/fracture-f7f9d8885454/poro-lefm-scaling-stress-and-vevp-code-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
