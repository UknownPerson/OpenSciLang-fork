---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-143856
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-c7f324802ccb/table2-ndvi-column-swap.json
paper: Differentiating between crop and soil effects on soil moisture dynamics | https://doi.org/10.5194/hess-28-2401-2024
kind: 反例
---

# 表 2 的植被指数列是否互换

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-0e6fbf93707a/original.json) 中的 `draft.artifact`。

> In Scholz et al. (HESS 28, 2401–2419, 2024), Table 2 (p. 2406) and Table 4 (p. 2410) are mathematically incompatible: no set of 64 sensors drawn from the 72-sensor network (24 locations × 3 depths) can yield the PC2-loading correlations in Table 4 from the printed Table 2 columns. Across all 16 depth–pair tests involving NDVI 31 May or 6 Jul 2021, the 3×3 Gram-matrix positive-semidefiniteness (Cauchy–Schwarz) bounds from Table 4 have the exact opposite sign to the pairwise correlations of Table 2, even under worst-case exclusion of any 8 sensors and half-ULP rounding on both tables (all-depths gaps 1.12–1.20; single-depth gaps 0.70–0.90;

## 依据

- [Differentiating between crop and soil effects on soil moisture dynamics](https://doi.org/10.5194/hess-28-2401-2024)
- [原投稿 #594](https://github.com/Ephemeral6/OpenSciLang/pull/594) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-c7f324802ccb/table2-ndvi-column-swap.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
