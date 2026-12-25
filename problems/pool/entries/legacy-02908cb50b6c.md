---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-112533
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-f22f227bf6b9/source-shift-s1-sign-flip.json
paper: Boundary Stabilization of Heat Equation with Multi-Point Heat Source | https://doi.org/10.3390/math9080834
kind: 反例
title_en: Shifting one heat source from 0.8 to 0.74 reverses the sign of S1. Keeping nominal feedback gives a positive eigenvalue near 0.387, challenging extrapolation to displaced sources.
---

# 一个热源的位置从 0.8 移至 0.74 后，S1 变号

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-02908cb50b6c/original.json) 中的 `draft.artifact`。

> 考察 Hu、Jin、Yan 2021 的标称状态反馈能否直接用于热源位置发生偏移的系统。取 Στ_i=0、σ=0，按本文推导使用 k_i=2τ_i/S1_nom。两位置参数的 S1 异号足以产生正实特征值，即存在指数增长的初值。取 τ=(10,−10)，名义位置 (0.6,0.8)，真实位置 (0.6,0.74)，S1 从 −0.8 变为 0.124，两个值都满足原文非零条件，闭环出现 μ≈0.38682519。这是对未经验证的鲁棒性外推的反例。原文的匹配位置定理、同号扰动下的一般稳定性与输出反馈稳定性均不由本例判定。

## 依据

- [Boundary Stabilization of Heat Equation with Multi-Point Heat Source](https://doi.org/10.3390/math9080834)
- [原投稿 #112](https://github.com/Ephemeral6/OpenSciLang/pull/112) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-f22f227bf6b9/source-shift-s1-sign-flip.json)。原作者列出的 18 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
