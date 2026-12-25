---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-212215
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-90387a107df8/shoreline-force.json
paper: Simulation of Sloped-Bed Tuned Liquid Dampers Using a Nonlinear Shallow Water Model | https://doi.org/10.3390/w16101394
kind: 提案
title_en: Two mirrored tank profiles have equal shoreline heights and zero force under a single-point rule. Integrating hydrostatic pressure along the wet slopes gives opposite forces of 2.8449 N/m.
---

# 两组镜像水面具有相同岸线高度，单点规则均预测零合力

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d3314cecd7dd/original.json) 中的 `draft.artifact`。

> 斜底水槽两侧岸线等高，水平合力就一定为零吗？沿用 Khanpour 等（Water 2024，doi:10.3390/w16101394）图15的尺寸，在逐柱静水压力近似下构造同水量、两岸高程均为 58 mm 的镜像初态。图17c 的单点规则两次均给零净力，沿湿坡积分和全槽动量收支却同得一正一负的 2.8449 N/m。差异来自坡上自由面形状，未据此判断原文受迫实验中的误差。

## 依据

- [Simulation of Sloped-Bed Tuned Liquid Dampers Using a Nonlinear Shallow Water Model](https://doi.org/10.3390/w16101394)
- [原投稿 #394](https://github.com/Ephemeral6/OpenSciLang/pull/394) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-90387a107df8/shoreline-force.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
