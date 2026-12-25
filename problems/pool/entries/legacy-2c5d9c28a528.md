---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150425
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-c3bb2f80e091/inflection-poisson-counterexample.json
paper: No Existence and Smoothness of Solution of the Navier-Stokes Equation | https://doi.org/10.3390/e24030339
kind: 反例
title_en: Three smooth channel flows have positive velocity at an interior point where its Laplacian vanishes. These counterexamples address the local singularity test and leave general three-dimensional regularity open.
---

# 三组光滑通道流都在内部某点满足速度拉普拉斯为零且流速为正

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2c5d9c28a528/original.json) 中的 `draft.artifact`。

> 投稿据 Dou (Entropy 24, 339, 2022) 12 页出版版 PDF，维护者对照出版版 HTML。作者在 §3.3–§4.3 与 Fig. 4 将“全域 F_x ≡ 0 时泊松方程退化为拉普拉斯方程并给出 u ≡ 0”混淆为“内域单点满足 ∇²u = F_x = 0 即构成奇点并迫使该点 u = 0”，据此宣称高雷诺数平面泊肃叶转捩与湍流不存在光滑解。构造三组严格满足三维不可压 Navier–Stokes 方程 (1)–(3)、零体力与上下壁面无滑移边界的闭式 C^∞ 精确反例（六次有理多项式解、常顺压梯度任意高 Re 全局有界本征模态解、依赖 y、z 的单向解 u(y,z,t)），均在内点精确实现 ∇²u = F_x = 0 且 u &gt; 0、处处光滑。前两组含壁法向正曲率区间。第三组原式为负曲率，另补两模态叠加解，在正时间实现壁法向与展向曲率 +5/16、−5/16 的无量纲抵消。另以精确一维格林函数说明椭圆算子的非局部性，并区分 §2 的进出口设定和 §3.2 仅用两壁条件的标量调和问题（调和反例 e^{πx/(2h)}cos(πy/(2h))）。原文不含离散数值耗散分析；本文在精确解上补充机械能收支分离（黏性耗散、压差功率、零壁面功与零数值耗散），并给出未编译的 Rattle/AnTT 四分之一网格整数见证草案。这些平行流反驳的是单点判据，未复现 §2 入口与初始扰动演化，也未解决一般三维正则性问题。

## 依据

- [No Existence and Smoothness of Solution of the Navier-Stokes Equation](https://doi.org/10.3390/e24030339)
- [原投稿 #245](https://github.com/Ephemeral6/OpenSciLang/pull/245) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-c3bb2f80e091/inflection-poisson-counterexample.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
