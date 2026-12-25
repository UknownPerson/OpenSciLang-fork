---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-070915
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/quake-99c18ff5b3c1/seafloor-elasticity-flac3d-audit.json
paper: Study on the influence of the seafloor soft soil layer on seismic ground motion | https://doi.org/10.5194/nhess-21-577-2021
kind: 反例
---

# 海床弹性方程与 FLAC3D 模型的对照

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a8cafad6b9b6/original.json) 中的 `draft.artifact`。

> Audit of Lan, Liu & Song (NHESS 21, 577–585, 2021) reveals six quantitative and structural defects affecting its published elastic parameterisation and its attribution of ground-motion differences to overlying seawater and seafloor soft soil: (1) Eq. (9) has a sign error in bulk modulus (K = V_P²ρ + (4/3)G instead of −(4/3)G) and Eq. (8) divides by zero (1 − 2μ' = 0) for all four Table 1 layers (μ' = 0.5); (2) Table 1 bulk moduli for the soft and first soil layers drop a factor of 10 (354 vs 3539 MPa and 478 vs 4782 MPa, implying unphysical V_P = 528 and 598 m/s) while Second-layer G is 221 vs 259.2 MPa (−14.7%);

## 依据

- [Study on the influence of the seafloor soft soil layer on seismic ground motion](https://doi.org/10.5194/nhess-21-577-2021)
- [原投稿 #641](https://github.com/Ephemeral6/OpenSciLang/pull/641) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/quake-99c18ff5b3c1/seafloor-elasticity-flac3d-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
