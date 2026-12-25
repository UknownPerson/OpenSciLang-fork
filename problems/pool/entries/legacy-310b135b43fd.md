---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133042
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/gravity-f90b6095ce95/phase-match-lc-interface.json
paper: Coupling light waves to gravitational waves | https://doi.org/10.1103/g96h-6dg6
kind: 提案
title_en: Equation (9) and Figure 2 give a shorter interaction length for the −1 sideband and roughly triple that length for +1. The prose reverses the labels in both editions.
---

# 式（9）与图 2 都给出 −1 边带的相互作用长度较短，+1 边带约为其三倍

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-310b135b43fd/original.json) 中的 `draft.artifact`。

> composer 草稿：把 Koufidis & McCall《Coupling light waves to gravitational waves》（出版版 PHYS. REV. D 112, 104033 (2025)，2025-11-12 出版；对照 arXiv:2502.12166v3）中“相位匹配 → 相互作用长度估计”这条关系拆成两个接口：I1 PhaseMatch(ω0, Ω, n, frame) → (k_(±1), ω_(±1), Δk_z)，I2 InteractionLength(δn, λ0, |λ_(±1)|, Λ, h_s, √(I_(±1)/I_(0)), frame) → L_c,(±1)。公式编号以出版版为准：相位匹配 Eq.(5)（第 3 页），d_u A = W·A 为 Eq.(8)（第 4 页），L_c 估计式为 Eq.(9)（第 4 页）；arXiv v3 中对应 Eq.(3)、Eq.(6)、Eq.(7)。单位约定 c=1，所有标量须在等离子体静止系给出。分立公式复算（论文光学参数 δn=0.14, λ0=352.94 nm, Λ=176.47 nm, h_s=1e-17, 阈值 1e-10）按 Eq.(9) 得 L_c,(-1)=6.3025e5 m、L_c,(+1)=1.89075e6 m。两支均超出草稿相干界，合成拒绝。另设 Ω/ω0=0.01、√强度比=h_s/2 时两支通过。

## 依据

- [Coupling light waves to gravitational waves](https://doi.org/10.1103/g96h-6dg6)
- [原投稿 #184](https://github.com/Ephemeral6/OpenSciLang/pull/184) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/gravity-f90b6095ce95/phase-match-lc-interface.json)。原作者列出的 15 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
