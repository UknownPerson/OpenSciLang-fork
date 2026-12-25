---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-225118
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/679d867fbaa03fecf691d8f4a7e1f8e834a31650/contributions/glacier-5abb138de878/icepack-hybrid-mass-advection-bfgs-audit.json
paper: icepack: a new glacier flow modeling package in Python, version 1.0 | https://doi.org/10.5194/gmd-14-4593-2021
kind: 反例
---

# Audit of Shapero et al. (2021) icepack v1.0: 4x HybridModel shear bug, 840.9x Fig. 4 mass error, 1st-order LaxWendroff & broken L-BFGS

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8b318ec4a01a/original.json) 中的 `draft.artifact`。

> Forensic code, equation, and figure audit of Shapero, Badgeley, Hoffman, and Joughin (2021, Geosci. Model Dev. 14, 4593-4616, doi:10.5194/gmd-14-4593-2021; CC BY 4.0; no corrigendum in Crossref or Copernicus) against published commit b78b0ee5 / Zenodo v1.0.0 (doi:10.5281/zenodo.4318150; identical Python sources) and icepack-paper v1.0 / commit 4db3dc28 (doi:10.5281/zenodo.5063264). Passing controls confirm exact 2D SSA stress balance in viscosity.py, exact modified-Schoof derivative and 5.95% (&lt;10%) peak stress difference at u=u_c (Eqs. 43-45), exact Legendre moments for piecewise-linear ocean pressure (hybrid.py:67-76, Fig.

## 依据

- [icepack: a new glacier flow modeling package in Python, version 1.0](https://doi.org/10.5194/gmd-14-4593-2021)
- [原投稿 #730](https://github.com/Ephemeral6/OpenSciLang/pull/730) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/679d867fbaa03fecf691d8f4a7e1f8e834a31650/contributions/glacier-5abb138de878/icepack-hybrid-mass-advection-bfgs-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
