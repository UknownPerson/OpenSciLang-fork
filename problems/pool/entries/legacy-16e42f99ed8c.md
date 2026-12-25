---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-120024
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-82b68942bfee/les-cutoff-vs-it-band.json
paper: Turbulence distortion matters in predicting inflow turbulence noise of future wind turbines | https://doi.org/10.5194/wes-11-299-2026
kind: 反例
title_en: With unknown numerical filtering, synthetic spectra with and without physical distortion both fit a slope of −3.708448 across 76 frequencies. A single exponent cannot isolate the cause.
---

# 数值滤波未知时，含畸变和不含畸变的合成谱在相同 76 个频点均能拟合出 −3.708448 的斜率

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-16e42f99ed8c/original.json) 中的 `draft.artifact`。

> 合成反例（草稿级）：当数值滤波未知时，单个固定点的谱拟合斜率不能唯一识别物理畸变。带玩具畸变和不带畸变的两组合成谱在 76 个相同频点上均可给出斜率 −3.708448。原论文第 3 节另有跨位置比较和线性化理论支持，此反例只针对用一个指数归因。按 8 m/s 工况、相同代表波长和简化冻结湍流估算，100 Hz 叶片段发射频率对应 11.2–16.6 Hz 的固定点频率，远高于图 7 讨论的约 0.1 和 1.6 Hz 数值截止尺度。这提示直接用 LES 检验高频结论时需要额外的分辨率和坐标系分析。未复拟合图 7，也未证明实际覆盖域为空或论文物理结论错误。

## 依据

- [Turbulence distortion matters in predicting inflow turbulence noise of future wind turbines](https://doi.org/10.5194/wes-11-299-2026)
- [原投稿 #138](https://github.com/Ephemeral6/OpenSciLang/pull/138) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-82b68942bfee/les-cutoff-vs-it-band.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
