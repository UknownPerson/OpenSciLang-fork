---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-170135
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-9357f7dc33a5/crank-nicolson-order-jacobian-and-positivity-audit.json
paper: Low-Complexity Numerical Approach for the Diffusion Equation with Variable Diffusion Coefficient | https://doi.org/10.3390/math14020285
kind: 反例
title_en: On an exact radial diffusion solution with zero spatial truncation error, both published schemes show first-order time convergence. A midpoint Crank–Nicolson control reaches second order.
---

# 在空间截断误差为零的径向扩散精确解上，两种刊出格式的时间收敛阶均为一阶，中点 Crank–Nicolson 对照达到二阶

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7daae22bd7c0/original.json) 中的 `draft.artifact`。

> Audit and counterexamples for M. Zarraga-Rodriguez, P. Fuentes & X. Insausti (Mathematics 2026, 14, 285, doi:10.3390/math14020285, published CC BY 4.0). Five checks of the printed formulas and their extensions: (1) Temporal consistency issue (Abstract, Secs. 3.1-3.2, Sec. 6, Table 1): Eq. (26) has truncation error O(dt + dr^2), without a uniform O(dr) bound for independently varied steps, and BOTH Standard Eqs. (24)-(25) and Alternative Eqs. (27)-(28) lag lambda(u) and lambda'(u) at t_i;

## 依据

- [Low-Complexity Numerical Approach for the Diffusion Equation with Variable Diffusion Coefficient](https://doi.org/10.3390/math14020285)
- [原投稿 #291](https://github.com/Ephemeral6/OpenSciLang/pull/291) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-9357f7dc33a5/crank-nicolson-order-jacobian-and-positivity-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
