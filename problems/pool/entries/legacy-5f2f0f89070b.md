---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-060018
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-3904c0a9a49d/knn-realtime-monotonicity-and-scaling-audit.json
paper: Reducing cloud contamination in aerosol optical depth (AOD) measurements | https://doi.org/10.5194/amt-14-2787-2021
kind: 反例
---

# 近邻算法实时估计中的单调性与尺度变换

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5f2f0f89070b/original.json) 中的 `draft.artifact`。

> Independent primary-source observable audit and algorithmic counterexamples for Schenzinger & Kreuter (2021, Atmos. Meas. Tech. 14, 2787–2798, doi:10.5194/amt-14-2787-2021). Tracing Figs. 3–7 and Eqs. (1)–(3) back to the single Innsbruck PMOD/WRC PFR instrument separates direct voltage/meteorological readings from Beer–Lambert and Ångström retrievals and shows that the aerosol track's cross-instrument colocation probe does not directly apply (one instrument, two screening algorithms, with different air-mass cutoffs: Multiplet enforces m &lt;= 6 while Clustering has no air-mass cutoff).

## 依据

- [Reducing cloud contamination in aerosol optical depth (AOD) measurements](https://doi.org/10.5194/amt-14-2787-2021)
- [原投稿 #630](https://github.com/Ephemeral6/OpenSciLang/pull/630) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-3904c0a9a49d/knn-realtime-monotonicity-and-scaling-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
