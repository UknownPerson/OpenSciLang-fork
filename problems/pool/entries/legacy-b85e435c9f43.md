---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-115802
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-757d6be3f8de/hpm-pulse-one-step.json
paper: Homotopy Perturbation ρ-Laplace Transform Method and Its Application to the Fractional Diffusion Equation and the Fractional Diffusion-Reaction Equation | https://doi.org/10.3390/fractalfract3020014
kind: 提案
title_en: For a positive Gaussian pulse on the full line, the first perturbation step produces negative values exactly when κ exceeds 1/2. At κ = 3/4 the minimum is −A/2.
---

# 全直线上取正振幅 A 的高斯脉冲，一阶摄动后恰在 κ 大于 1/2 时出现负值

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b85e435c9f43/original.json) 中的 `draft.artifact`。

> composer 提案：核对 Sene & Fall (Fractal Fract. 2019, 3(2), 14) 的 §2 式 (1)–(5)、§3 式 (7)–(12)、§4 式 (13)–(28)、§5 式 (29)–(43)、§6 表 1，写出有向映射 (α, ρ, K, f, x, t) → τ=(t^ρ/ρ)^α → κ=Kτ/(ℓ²Γ(1+α)) → u。原文没有局域脉冲：初值是 x&gt;0 上的 e^x−1（式 14），x=0 处无边界条件，也没有扩散系数和单位，所以“非负局域脉冲一步后最小值”这一检验在原文中不直接适用，已记为错配。替代检验把原文 §3 的 HPM 第一步（式 18–20 的同一递推）用到高斯脉冲 f=A·exp(−x²/ℓ²) 上：A&gt;0、κ≥0 时全线下确界为 min(A(1−2κ),0)，当且仅当 κ&gt;1/2 时变负（测试：κ=3/4 得 −A/2）；u1 项在全直线上质量为 0，但将高斯移至 x0=1 后在半直线 x&gt;0 上（A=ℓ=1）质量变化为 −Kτf'(0)/Γ(1+α)，其中 −f'(0)≈−0.7358，取决于未给出的 x=0 边界。中心高斯的 HPM 级数（A=ℓ=K=ρ=1，x=0）在 α=1 时于 0≤t&lt;1/4 绝对收敛，t=1/4 条件收敛，t&gt;1/4 发散。0&lt;α&lt;1 且 t&gt;0 时项的模最终发散（测试 α=0.5、0.9）。

## 依据

- [Homotopy Perturbation ρ-Laplace Transform Method and Its Application to the Fractional Diffusion Equation and the Fractional Diffusion-Reaction Equation](https://doi.org/10.3390/fractalfract3020014)
- [原投稿 #130](https://github.com/Ephemeral6/OpenSciLang/pull/130) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-757d6be3f8de/hpm-pulse-one-step.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
