---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130146
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-22e2e951a389/annular-average-reference.json
paper: Simplified Transition and Turbulence Modeling for Oscillatory Pipe Flows | https://doi.org/10.3390/en14051410
kind: 提案
title_en: Exact area weighting converts a linearly interpolated radial velocity profile to a pipe average. Reversing phase at one radius can cancel the reference used for normalization.
---

# 对线性插值的圆管径向速度剖面精确做面积加权，得到截面均值

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c0e9a32ab98e/original.json) 中的 `draft.artifact`。

> 将圆管径向速度剖面换成可独立复算的截面平均值：精确积分线性插值上的面积权重，再构造只翻转一个半径处相位就使整体归一化参考消失的正负对照。

## 依据

- [Simplified Transition and Turbulence Modeling for Oscillatory Pipe Flows](https://doi.org/10.3390/en14051410)
- [原投稿 #171](https://github.com/Ephemeral6/OpenSciLang/pull/171) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-22e2e951a389/annular-average-reference.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
