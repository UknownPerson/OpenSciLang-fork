---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-122437
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-8ac0af9224e7/conditional-merge-interface.json
paper: Geostatistical Integration of Coarse Resolution Satellite Precipitation Products and Rain Gauge Data to Map Precipitation at Fine Spatial Resolutions | https://doi.org/10.3390/rs9030255
kind: 提案
title_en: A proposed satellite and rain gauge merging procedure matches accumulation periods and spatial coverage, preserves signed differences and accepts zero rainfall while rejecting negative estimates.
---

# 卫星与雨量站降水融合草案要求对齐积算时段和空间范围，保留卫星差量的正负号，接受零雨量并拒绝负降水估计

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-826faadb87e1/original.json) 中的 `draft.artifact`。

> 拆开条件融合的卫星差量与雨量站融合：严格对齐积算期和空间支持，保留有符号差量，区分合法零雨量与负估计拒绝。

## 依据

- [Geostatistical Integration of Coarse Resolution Satellite Precipitation Products and Rain Gauge Data to Map Precipitation at Fine Spatial Resolutions](https://doi.org/10.3390/rs9030255)
- [原投稿 #154](https://github.com/Ephemeral6/OpenSciLang/pull/154) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-8ac0af9224e7/conditional-merge-interface.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
