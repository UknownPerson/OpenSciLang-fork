---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-063516
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-db4580bc861b/beam-covariance.json
paper: Dual-lidar profilers for measuring atmospheric turbulence | https://doi.org/10.5194/wes-11-825-2026
kind: 提案
---

# 两台五束激光雷达偏航 45° 时如何分辨水平速度协方差的正负

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b62a93dbab74/original.json) 中的 `draft.artifact`。

> 两台五束激光雷达相对偏航 45°，哪一项观测能分辨水平速度协方差的正负？按 Thiébaut 与 Luxcey 图 4 的理想几何，构造两组风速统计，让 A 台逐束方差和 B 台方差总和都不变。B 台两对斜束的平均方差互换，揭示协方差从 +1 变成 −1 m²/s²。在同一风向下，顺风方差从 3.88 降至 1.96 m²/s²。这个合成对照能检出仅看总和会漏掉的旋转符号错误。

## 依据

- [Dual-lidar profilers for measuring atmospheric turbulence](https://doi.org/10.5194/wes-11-825-2026)
- [原投稿 #483](https://github.com/Ephemeral6/OpenSciLang/pull/483) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-db4580bc861b/beam-covariance.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
