---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-143929
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-722823101c33/table4-bias-dilution-and-appendix-a-audit.json
paper: Evapotranspiration over agroforestry sites in Germany | https://doi.org/10.5194/bg-17-5183-2020
kind: 反例
---

# 表 4 中偏差的稀释效应与附录 A 的计算

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-bd2ed6ba47e8/original.json) 中的 `draft.artifact`。

> Primary-source audit of Markwitz, Knohl, & Siebicke (Biogeosciences 17, 5183–5208, 2020; https://doi.org/10.5194/bg-17-5183-2020) establishes four quantitative internal contradictions: (1) Table 4 (p. 5192) violates the exact paired-difference identity RMSE^2 = ((n-1)/n)*SD^2 + Bias^2 (and population-SD RMSE^2 = SD^2 + Bias^2) beyond worst-case half-ULP rounding in 13 of 17 rows, by up to +10.14 W m^-2 in RMSE (Forst MC ECEB/EC: 74.7 vs. 64.56 W m^-2; Mariensee AF ECEB/EC: 79.8 vs. 69.67 W m^-2) and up to 5.62x in |Bias| (Forst AF EC-LC/EC: -2.1 vs. implied [11.62, 11.98] W m^-2; Reiffenhausen AF EC-LC/EC: -2.7 vs. [14.59, 14.93] W m^-2);

## 依据

- [Evapotranspiration over agroforestry sites in Germany](https://doi.org/10.5194/bg-17-5183-2020)
- [原投稿 #596](https://github.com/Ephemeral6/OpenSciLang/pull/596) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-722823101c33/table4-bias-dilution-and-appendix-a-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
