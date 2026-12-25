---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-063636
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-9b28c44fdb17/rainforest-qpe-mathematical-audit.json
paper: RainForest: a random forest algorithm for quantitative precipitation estimation over Switzerland | https://doi.org/10.5194/amt-14-3169-2021
kind: 反例
---

# RainForest 定量降雨估计的公式与实现

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-030a9a70dc6c/original.json) 中的 `draft.artifact`。

> Quantitative audit of Wolfensberger et al. (Atmos. Meas. Tech., 14, 3169-3193, 2021; DOI: 10.5194/amt-14-3169-2021; no corrigendum on Crossref/Copernicus) identifies seven mathematical, dimensional, statistical, optimization, mass-conservation, and score-tally defects across the published RainForest QPE algorithm: (1) the 3x3 local z-score outlier filter (|z| &gt; 3, Sect. 5.1) is mathematically vacuous by Samuelson's inequality (max |z| &lt;= sqrt(8) = 2.8284 &lt; 3 for pop SD and &lt;= 8/3 = 2.6667 &lt; 3 for sample SD); (2) 5-min temporal disaggregation (Sect. 5.2, Eq.

## 依据

- [RainForest: a random forest algorithm for quantitative precipitation estimation over Switzerland](https://doi.org/10.5194/amt-14-3169-2021)
- [原投稿 #634](https://github.com/Ephemeral6/OpenSciLang/pull/634) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-9b28c44fdb17/rainforest-qpe-mathematical-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
