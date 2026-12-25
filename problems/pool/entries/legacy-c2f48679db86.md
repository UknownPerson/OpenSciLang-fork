---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-112552
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-9615528a9196/n1-closed-form-mass-budget.json
paper: Asymptotic Behavior for the Discrete in Time Heat Equation | https://doi.org/10.3390/math10173128
kind: 提案
title_en: For the one-dimensional heat equation on the whole line, exact kernel checks recover unit mass and additive source contributions. The insulation test requires a separate bounded grid.
---

# 全直线上的一维离散时间热方程经精确核算，热核积分为 1，体热源逐步累加

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c2f48679db86/original.json) 中的 `draft.artifact`。

> 原文（Abadias & Alvarez, Mathematics 10(17):3128, 2022, CC BY 4.0）研究的是全空间 R^N 上的后向差分离散时间热方程 (3)/(4)/(11)，没有有界区域，也就没有边界条件，所以简报里“切换绝热边界”这一检验在原文中无对应条件。原文能直接支撑的是零热源时的总热量守恒（Remark 5，由 Proposition 1(ii) 推出），以及非齐次项的 Duhamel 表示 (12)–(14)。本草稿选取 N=1 这一可精确表示的特例：由 (6) 加半整数阶 MacDonald 函数的有限和闭式，得到 G_{n,h}(x)=h^{-1/2} P_n(s) e^{-s}，s=|x|/sqrt(h)，P_n 系数为有理数。在此特例上用 Fraction 精确核对了 Prop 1(ii) 质量为 1、Prop 1(v) 二阶矩为 2Nnh、Prop 1(iv) 递推（x≠0），以及按 (14) 叠加体热源后总热量满足 M_n = ∫f + h·Σ_{j≤n}∫g(jh,·)。零热源时 M_n 不变，体热源贡献逐步可加。替代检验是：把“绝热边界”换成全空间上的“无穷远处净通量趋零或利用卷积的质量恒等式”。另外给出一个原文之外的有界网格扩展（隐式 Euler、三对角差分），精确展示 Neumann（绝热）边界下总和守恒，Dirichlet 下总和的变化恰等于每步的离散边界净输入。以上全部属于测试级证据；AnTT 等式与 Rattle 前置条件只是草案，未构建、未证明（待跑）。

## 依据

- [Asymptotic Behavior for the Discrete in Time Heat Equation](https://doi.org/10.3390/math10173128)
- [原投稿 #113](https://github.com/Ephemeral6/OpenSciLang/pull/113) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-9615528a9196/n1-closed-form-mass-budget.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
