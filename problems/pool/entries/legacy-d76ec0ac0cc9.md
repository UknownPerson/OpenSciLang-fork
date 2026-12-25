---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-183353
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-b36098664f95/betz-momentum-wake-and-shape-factor-audit.json
paper: Wind Turbine Performance in Very Large Wind Farms: Betz Analysis Revisited | https://doi.org/10.3390/en13051078
kind: 反例
title_en: Substitution into Eq. (14) yields a factor of two on mean g missing from Eq. (15). In a synthetic forward-flow case, this changes 4/25 to 1/4 while preserving quadratic scaling.
---

# 代入式（14）后，平均 g 前比式（15）多一个因子 2

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d76ec0ac0cc9/original.json) 中的 `draft.artifact`。

> West & Lele (2020), with Wang & Yang (2023) as a comparison. For a normalized 1D streamtube at C_T′=2, the momentum term of Eq. (10) yields 4/9 versus 8/9 and its pressure term changes by −8/3 under unit pressure shift. Substitution in Eq. (14) gives a factor 2 on mean g absent in Eq. (15). In a synthetic forward-flow case this changes 4/25 to 1/4. The leading quadratic scaling survives. β&lt;1 conflicts with Eq. (8) for any nonzero mean using the same positive weights, whereas the α test assumes nonnegative streamwise velocity. The quoted 3.5% bound remains conservative under these assumptions.

## 依据

- [Wind Turbine Performance in Very Large Wind Farms: Betz Analysis Revisited](https://doi.org/10.3390/en13051078)
- [原投稿 #331](https://github.com/Ephemeral6/OpenSciLang/pull/331) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-b36098664f95/betz-momentum-wake-and-shape-factor-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
