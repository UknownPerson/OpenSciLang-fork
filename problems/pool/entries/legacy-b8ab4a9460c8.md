---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-115910
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/oscillator-0d35531ed3f2/oa-collective-period.json
paper: Conservative dynamics in phase oscillator networks | https://doi.org/10.1088/2632-072x/ae669b
kind: 提案
title_en: A 200-oscillator test reproduces the predicted collective angular frequency of 17/16. At zero order-parameter amplitude, the collective phase and fundamental period are undefined.
---

# 200 个振子的算例复得理论集体角频率 17/16

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b8ab4a9460c8/original.json) 中的 `draft.artifact`。

> 由 Pikovsky（2026）式 (13)–(16) 的全局余弦耦合提取 Ott–Antonsen 约化模型。Z=R exp(iΘ)，R&gt;0 时 Ṙ=−γR、Θ̇=Ω=ω₀+ε(1+R²)/2。γ=0 且 ω₀Ω≠0 时，正周期之比为 |ω₀/Ω|。R=0 时只能计算向量场系数，集体相位和基本周期均无定义。整数比例草案以 i16/u8 为输入，未编译。取 ω₀=1、ε=1/10、R=1/2，理论 Ω=17/16，独立复算 N=200 的有限样本得到 1.06250。出版版式 (16) 中间式按式 (15) 的 H 定义代入时与最右端不符，本稿取最右端并另作代数核对。Qin 等（2021）的对称扩散耦合不满足同一约化条件。

## 依据

- [Conservative dynamics in phase oscillator networks](https://doi.org/10.1088/2632-072x/ae669b)
- [原投稿 #134](https://github.com/Ephemeral6/OpenSciLang/pull/134) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/oscillator-0d35531ed3f2/oa-collective-period.json)。原作者列出的 16 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
