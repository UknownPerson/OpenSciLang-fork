---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-131508
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-d100adae32a7/quantile-step.json
paper: Numerical Simulation of Feller’s Diffusion Equation | https://doi.org/10.3390/math7111067
kind: 提案
title_en: Under the printed explicit update at γ = 0, the weighted node sum can change even with fixed cumulative probability. Nodes in the example first collide at ηΔt = 3/5 length units.
---

# 按印刷显式格式取 γ = 0，固定累计概率仍允许节点加权和改变

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-3d665f36b6ef/original.json) 中的 `draft.artifact`。

> 固定累计概率并不固定节点加权和。按 §3 印出的显式格式取 γ=0，一步后加权和增加 ηΔt(P_N−P_0)。同一脉冲在 ηΔt=3/5 个长度单位时首次发生节点相撞。

## 依据

- [Numerical Simulation of Feller’s Diffusion Equation](https://doi.org/10.3390/math7111067)
- [原投稿 #179](https://github.com/Ephemeral6/OpenSciLang/pull/179) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-d100adae32a7/quantile-step.json)。原作者列出的 1 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
