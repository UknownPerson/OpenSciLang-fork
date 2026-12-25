---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-073418
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-6dc4bbd5d3e1/sia-stencil-adjoint-units-audit.json
paper: Universal differential equations for glacier ice flow modelling | https://doi.org/10.5194/gmd-16-6671-2023
kind: 反例
---

# 浅冰近似的差分格式、伴随计算和单位核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-df2d089f15d6/original.json) 中的 `draft.artifact`。

> Audit of Bolibar et al. (Geosci. Model Dev. 16, 6671–6687, 2023) and archived ODINN.jl v0.2.0 (Zenodo 10.5281/zenodo.8033313, inspected read-only; no corrigendum published). (1) Appendix A Eqs. (A2)–(A3) (p. 6681) differentiate ice thickness H instead of surface elevation S = B + H (plus index i/j collision in Eq. A3), yielding D = 0 on an inclined uniform-thickness slab (exact D = 2085.02 m^2/yr) and a 16x underestimate on a sloped wedge, contradicting ODINN.jl's SIA code. (2) Appendix A Eqs. (A7)–(A12) (p. 6682) claim H^{i+1} &gt;= 0 whenever b_dot = 0 and dt &lt;= dx^2/(4 D_max), refuted on a 5x5 sloped-margin grid at dt = 0.9*dt_CFL (exact H^{i+1}_{2,2} = -3.25 m);

## 依据

- [Universal differential equations for glacier ice flow modelling](https://doi.org/10.5194/gmd-16-6671-2023)
- [原投稿 #647](https://github.com/Ephemeral6/OpenSciLang/pull/647) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-6dc4bbd5d3e1/sia-stencil-adjoint-units-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
