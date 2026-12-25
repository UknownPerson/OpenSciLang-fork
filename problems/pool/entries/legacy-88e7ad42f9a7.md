---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143232
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-f61e5a389721/wavelength-unstated.json
paper: Deep Neural Networks for Aerosol Optical Depth Retrieval | https://doi.org/10.3390/atmos13010101
kind: 反例
title_en: The aerosol optical depth study leaves the target wavelength and holdout grouping unspecified. Its validation mean absolute error of 0.00443 cannot establish performance at entirely new stations.
---

# 气溶胶光学厚度研究未明确目标波长和随机留出的分组单位

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-88e7ad42f9a7/original.json) 中的 `draft.artifact`。

> Zbizika 等 (2022) 的方法段未指明 AOD 目标波长，只说明随机留出 20% 数据，未明确分组单位。因此正文 MAE=0.00401/0.00443 分别描述域内训练与验证结果，既不能当外推误差，也不能与对照文献 (Remote Sens. 14, 1411, 500 nm、±30 min、留一站) 直接比较。两个合成例：(1) 不同波长造成的 AOD 差异可能超过文中声称的误差：τ500=0.08、Ångström 指数 α≥0.383 时，440 nm 与 500 nm 的 AOD 差已大于 0.00401；(2) 式(1)在经纬度“度”空间求距离，在 78°N 下两场相同亮温的火点 I 完全相等，但大圆距离相差 4.8 倍，还可出现距离更远、强度反而更大的情况。另外，§3.2 的 MAEval 降幅 0.001738 与文中数字自算的 0.001868 不符，而 42.167% 恰好等于验证集相对降幅，文中却说它是 MAEtraining 的降幅。

## 依据

- [Deep Neural Networks for Aerosol Optical Depth Retrieval](https://doi.org/10.3390/atmos13010101)
- [原投稿 #219](https://github.com/Ephemeral6/OpenSciLang/pull/219) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-f61e5a389721/wavelength-unstated.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
