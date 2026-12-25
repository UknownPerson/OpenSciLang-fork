---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130229
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/phonon-541414ea9561/spectral-bose-interface.json
paper: Phonon–Phonon Interactions in the Polarization Dependence of Raman Scattering | https://doi.org/10.1021/acs.jpcc.3c03850
kind: 提案
title_en: Omitting 2π when converting Raman shifts to angular frequency raises the thermal occupation from 1.557 to 12.17 at 100 cm⁻¹ and 290 K. At fixed frequency the polarization pattern survives.
---

# 在 290 K、100 cm⁻¹ 下，把拉曼位移换算为角频率时漏乘 2π，热占据数会从 1.557 变为 12.17

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ec71e390ed7b/original.json) 中的 `draft.artifact`。

> composer 草稿：把 Benshalom 等 (J. Phys. Chem. C 127, 18099–18106, 2023; PMC10510386) 的 eq 7 I(Ω,T)_{μνξρ} = Σ_{λλ'} χ*^{μν}_λ χ^{ξρ}_{λ'} [n(Ω,T)+1] J_{λλ'}(Ω) 拆成两个接口：A = 谱函数 J(Ω)（eq 5、6、8：G^{-1}=g0^{-1}+Σ，g0=diag(2ω_s/(Ω²−ω_s²))，Σ=[[iΓ_Ag,γ],[γ,iΓ_Bg]]）；B = 张量收缩与 Stokes 热权重 [n(Ω,T)+1]（eq 7、9、2）。对齐结论：(1) 接口 A 对所有频率量是 −1 次齐次的，Ω、ω_s、Γ、γ 只需同一单位（cm^-1 或 rad/s 均可，J 按 1/单位 缩放；脚本中比值 1.0 只是齐次性的同义反复，不是物理检验）；(2) 接口 B 的 n(Ω,T) 定义在能量 ℏΩ 上（原文 eq 7 下方），Ω 必须是角频率；若以 cm^-1 记谱，须用 x=hcν̃/k_BT（c2=1.43877688 cm·K），将波数乘光速后漏掉 2π 时 290 K、100 cm^-1 处 n 从 1.557 变成 12.17；但在固定 Ω 下 n+1 是公共标量，只改相邻峰的相对权重，不改单峰的偏振图样；(3) 两个极限分开写：低频极限 Ω→0 时 (n+1)·x→1（实测 1.000025 @ x=4.96e-5；这不是长波极限，光学声子在 q→0 时 Ω 不趋于 0）；

## 依据

- [Phonon–Phonon Interactions in the Polarization Dependence of Raman Scattering](https://doi.org/10.1021/acs.jpcc.3c03850)
- [原投稿 #175](https://github.com/Ephemeral6/OpenSciLang/pull/175) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/phonon-541414ea9561/spectral-bose-interface.json)。原作者列出的 15 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
