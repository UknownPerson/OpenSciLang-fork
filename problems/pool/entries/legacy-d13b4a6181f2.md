---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-190218
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/847598d5cae2fd5791f5ff39a266612e15ef92ef/contributions/rain-2b8b5185d1f2/crisp-acqr-csi-phase-netcdf-audit.json
paper: A multidimensional daily precipitation dataset (1998–2024) over the Third Pole with uncertainty estimates and precipitation phase information | https://doi.org/10.5194/essd-18-9095-2026
kind: 反例
---

# Quantitative audit & counterexamples for CRISP (Lyu & Yong, ESSD 2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d13b4a6181f2/original.json) 中的 `draft.artifact`。

> Quantitative audit of Yi Lyu and Bin Yong (2026, Earth Syst. Sci. Data, 18, 9095-9122, https://doi.org/10.5194/essd-18-9095-2026; CC BY 4.0; zero published corrigenda on Crossref or Copernicus) verified directly against the published PDF/JATS XML, the authors' archived production source code CRISP_UP.py (https://doi.org/10.5281/zenodo.19567996, SHA-256 fbb10e9a...), and the published NetCDF4 data cube CRISP_2022.nc (https://doi.org/10.5281/zenodo.22045710, 29,200,000 cells, SHA-256 5ae0b743...).

## 依据

- [A multidimensional daily precipitation dataset (1998–2024) over the Third Pole with uncertainty estimates and precipitation phase information](https://doi.org/10.5194/essd-18-9095-2026)
- [原投稿 #691](https://github.com/Ephemeral6/OpenSciLang/pull/691) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/847598d5cae2fd5791f5ff39a266612e15ef92ef/contributions/rain-2b8b5185d1f2/crisp-acqr-csi-phase-netcdf-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：核查有关样本重叠的判断。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
