---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090421
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-faa6b734d74a/period2-closed-form.json
paper: Asymptotically Periodic and Bifurcation Points in Fractional Difference Maps | https://doi.org/10.3390/fractalfract9040231
kind: 提案
title_en: At h = 2 and K = 9/4, the fractional logistic map’s period-doubling equations yield 1/3 and 2/3. These algebraic candidates alone cannot establish stability or convergence.
---

# 取 h = 2、K = 9/4，分数阶逻辑斯蒂映射的倍周期方程给出 1/3 和 2/3

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-6bd8b8ec7dec/original.json) 中的 `draft.artifact`。

> Edelman 2025 的 Theorem 1 在 n=1 时给出 Caputo 分数阶 logistic 映射非零不动点的倍周期候选条件。取 G_K(x)=x−Kx(1−x)，0&lt;α&lt;1，h&gt;0，K&gt;1，令 C=(2/h)^α，则 K_bif=1+C。K&gt;K_bif 时式 (10)–(11) 有非退化实数解，x1+x2=(C+K−1)/K，(x2−x1)²=(C+K−1)(K−1−C)/K²。h=2 时 K_bif=2，取 K=9/4 得 x1=1/3、x2=2/3。复核用差分核生成函数直接得到 l=2 的系数。以上代数条件不单独保证稳定性或轨道收敛。取 α=0.5、h=1、x0=0.3，K=K_bif±0.01 时两侧在 n=8000 的相邻差均约 10⁻⁷，n=16000 时超临界一侧约 0.052。有限次迭代可能掩盖分岔。对读论文 ref-4dec6dd94299 为整数阶有理差分方程。

## 依据

- [Asymptotically Periodic and Bifurcation Points in Fractional Difference Maps](https://doi.org/10.3390/fractalfract9040231)
- [原投稿 #78](https://github.com/Ephemeral6/OpenSciLang/pull/78) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-faa6b734d74a/period2-closed-form.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
