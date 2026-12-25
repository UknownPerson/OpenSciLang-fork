---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-195854
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/44bff195234b5fb93dae6c7382057e9140b20a02/contributions/evap-7d3a683e050e/tseb-uav-equations-tables-audit.json
paper: Tracking crop evapotranspiration and water stress across seasons using multi-sensor UAV observations | https://doi.org/10.5194/bg-23-7253-2026
kind: 反例
---

# Quantitative audit of TSEB-PT equations, LE-ET tables, and humidity/ET0 domains in Bates et al. (2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8d39a9a736ca/original.json) 中的 `draft.artifact`。

> Independent mathematical, physical, thermodynamic, and table-consistency audit of Bates, Montzka, Vereecken, and Jonard (2026), 'Tracking crop evapotranspiration and water stress across seasons using multi-sensor UAV observations' (Biogeosciences, 23, 7253-7288, https://doi.org/10.5194/bg-23-7253-2026; CC BY 4.0, published 2026-10-16, no corrigendum on Crossref or Copernicus). Six distinct, quantitatively verified defects break the published TSEB-PT equations, reported flux-vs-ET statistics, meteorological table units, and evapotranspiration domain definitions when taken as printed: (1) Appendix A4 radiometric decomposition & clumping Eqs. (A10)-(A14) (p. 7274): Eq.

## 依据

- [Tracking crop evapotranspiration and water stress across seasons using multi-sensor UAV observations](https://doi.org/10.5194/bg-23-7253-2026)
- [原投稿 #701](https://github.com/Ephemeral6/OpenSciLang/pull/701) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/44bff195234b5fb93dae6c7382057e9140b20a02/contributions/evap-7d3a683e050e/tseb-uav-equations-tables-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：潜热换算依赖相同样本与相同条件。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
