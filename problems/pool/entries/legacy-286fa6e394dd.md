---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-193219
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/e7702c4622428b84e4270eb132fd6e83ef21104c/contributions/quake-a09c6e528d0e/delta-a-normalization-and-correlation-audit.json
paper: Estimating ground motion intensities using simulation-based estimates of local crustal seismic response | https://doi.org/10.5194/nhess-24-3519-2024
kind: 反例
---

# Quantitative audit of Agrawal & McCloskey (2024): Delta-A normalization, attenuation regression, correlation, and supplement defects

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-286fa6e394dd/original.json) 中的 `draft.artifact`。

> Independent mathematical, statistical, code-vs-paper, and full-dataset audit of Agrawal and McCloskey (2024), 'Estimating ground motion intensities using simulation-based estimates of local crustal seismic response' (Nat. Hazards Earth Syst. Sci., 24, 3519-3536, https://doi.org/10.5194/nhess-24-3519-2024; CC BY 4.0, no corrigendum or erratum on Crossref or Copernicus). Replicating all 40 simulated earthquakes from Supplement Dataset S1 (ds01.zip, 40 NetCDF files x 19,994 receivers) and archived GitHub outputs (GroundMotionCalc) matches 40/40 horizontal correlations in Fig. 7a (max |diff| = 0.0048), 40/40 vertical correlations in Fig. S5 (max |diff| &lt;= 0.005), Fig.

## 依据

- [Estimating ground motion intensities using simulation-based estimates of local crustal seismic response](https://doi.org/10.5194/nhess-24-3519-2024)
- [原投稿 #698](https://github.com/Ephemeral6/OpenSciLang/pull/698) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/e7702c4622428b84e4270eb132fd6e83ef21104c/contributions/quake-a09c6e528d0e/delta-a-normalization-and-correlation-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
