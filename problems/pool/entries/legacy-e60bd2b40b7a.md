---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-112616
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-92616df6e603/euler-energy-split.json
paper: On the Existence of Leray-Hopf Weak Solutions to the Navier-Stokes Equations | https://doi.org/10.3390/fluids6010042
kind: 提案
title_en: In a periodic shear example, the printed implicit Euler energy balance leaves a residual of −40/1681 at the first step for n = 4. Doubling the viscous coefficient restores balance.
---

# 周期剪切流算例取 n = 4 时，印刷的隐式欧拉能量式首步残差为 −40/1681

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e60bd2b40b7a/original.json) 中的 `draft.artifact`。

> 原文 Berselli & Spirito, Fluids 6(1):42 (2021) 支持本检验：其能量收支只含黏性耗散和（隐式 Euler 的）数值耗散，边界做功被边界条件 (2) 置零。选取的必要条件是 §5.3 隐式 Euler 每步能量等式。按 (34) 取 ψ=ũ_n^m 并用原文给出的 (a−b,a)=(a²−b²)/2+(a−b)²/2，应得 ‖ũ^m‖² − ‖ũ^{m−1}‖² + ‖ũ^m − ũ^{m−1}‖² + 2κ_nν‖∇ũ^m‖² = 0；但出版版 HTML 和 PDF 中的 (35) 印作 κ_nν（缺因子 2）。测试：在 T³ 上的周期扩展示例（平方范数除以 |T³|/2）中，取精确剪切模 u=(a sin z,0,0)（非线性项恒为零，迭代可用有理数精确算），修正式残差恒为 0，印刷式残差非零（n=4,m=1 时 = −40/1681）。这处系数不一致可局部修正，未据此判断整个定理。(36)–(38) 对初始近似能量的上界仍成立，(42) 中的 2ν 需要修正式才能推出，修正式下 (42) 在测试中成立。测试同时把总能量损失精确拆成黏性项与数值项 Σ‖ũ^m−ũ^{m−1}‖²，后者随 κ_n 减半而约减半（O(κ_n)）；边界做功为 0。反面接口：平面 Couette 流违反 (2)(iii)，能量平衡需要边界做功项（按 ½‖u‖² 计，ν‖∇u‖² = 12 = 边界输入功率），已超出原文适用范围。AnTT 命题与 Rattle 契约只是草稿，未构建、未证明（待跑）。

## 依据

- [On the Existence of Leray-Hopf Weak Solutions to the Navier-Stokes Equations](https://doi.org/10.3390/fluids6010042)
- [原投稿 #115](https://github.com/Ephemeral6/OpenSciLang/pull/115) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-92616df6e603/euler-energy-split.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
