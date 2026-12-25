---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-154017
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chaos-4385ae8e1795/line-eq-ftle-contract.json
paper: Singular attractors of chaotic systems with line equilibrium | https://doi.org/10.1088/1742-6596/3027/1/012015
kind: 提案
title_en: At b = 0.2, a variational calculation gives finite-time growth of 0.06574 in one direction. That single measurement cannot determine the asymptotic largest Lyapunov exponent.
---

# 取 b = 0.2，变分计算得到单一方向的有限时间增长率 0.06574

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-49885d34faa8/original.json) 中的 `draft.artifact`。

> 模型员草稿。按投稿对 Magnitskii 2025（J. Phys.: Conf. Ser. 3027 012015）系统 (1) 的转录，ẋ=z，ẏ=−ay+xz，ż=z−bz²−xy，a=1.62，b=0.2。维护者核对了 Jafari 与 Sprott 2015 年勘误表 1 的 LE9，经 y 反号与本式等价。给出百分位整数的横向特征多项式、散度与鞍点判定，以及有限时间定向增长率请求的筛选草案。平衡线横向根由 λ²+(a−1)λ+x*²−a=0 给出，a&gt;1 时 x*²&gt;a 的部分横向吸引，x*²=a 多出零根。投稿中四个 RK4 步长与四个扰动量的有限窗口读数均为正，约 0.063–0.065。b=0.2002 对照为 +0.00034，分块标准误估计约 0.00045。h=0.2、0.4 的两次粗步试验接近平衡线，不能外推到所有更大步长。独立 DOP853 变分检验在 b=0.2、去暂态 500、窗口 2000 时得到 0.06574。单一初始方向的有限时间增长率不是最大奇异值定义的指数，也不能判定无穷时极限或排除数值误差。对照文献 Entropy 23(3):261 的符号函数模型在指定参数下无平衡，但 tanh 光滑化引入了平衡点，Caputo 记忆项另需处理。Rattle/AnTT 未构建、未证明。

## 依据

- [Singular attractors of chaotic systems with line equilibrium](https://doi.org/10.1088/1742-6596/3027/1/012015)
- [原投稿 #254](https://github.com/Ephemeral6/OpenSciLang/pull/254) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chaos-4385ae8e1795/line-eq-ftle-contract.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
