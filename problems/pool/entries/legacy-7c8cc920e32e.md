---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-020551
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/4c3d8cc11e45bce0be8fe2adcaf8855a9d5ba6c9/contributions/evap-2a8a03a54c32/synthesized-et-aggregation-metrics-eq1-and-tables-audit.json
paper: Synthesis of global actual evapotranspiration from 1982 to 2019 | https://doi.org/10.5194/essd-13-447-2021
kind: 反例
---

# Unweighted continental/decadal aggregation, Table 14 July-selection bug, Eq. (1) 10^6x unit error, and cross-scale pipeline audit of Elnashar et al. (2021)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7c8cc920e32e/original.json) 中的 `draft.artifact`。

> Primary-source equation, cross-scale aggregation, validation-metric, and visual-table audit (kind=counterexample, AI-assisted; static uncompiled composable Rattle/AnTT contract, rattle_build_executed: false) of Elnashar, Wang, Wu, Zhu & Zeng (2021, Earth Syst. Sci. Data 13, 447-480, https://doi.org/10.5194/essd-13-447-2021; zero published corrigenda on Crossref and Copernicus). Six verified quantitative counterexample groups falsify core equations, global headline statistics, and validation bounds. CE1 (Eqs. 1-5 & Fig. 2c, pp. 450-452): Eq. (1) prints ET = (LE_bar / lambda) * 3600 * 24 with LE misstated twice as W m^-2 s^-1 (instead of W m^-2) and lambda = 2.45 MJ kg^-1;

## 依据

- [Synthesis of global actual evapotranspiration from 1982 to 2019](https://doi.org/10.5194/essd-13-447-2021)
- [原投稿 #761](https://github.com/Ephemeral6/OpenSciLang/pull/761) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/4c3d8cc11e45bce0be8fe2adcaf8855a9d5ba6c9/contributions/evap-2a8a03a54c32/synthesized-et-aggregation-metrics-eq1-and-tables-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
