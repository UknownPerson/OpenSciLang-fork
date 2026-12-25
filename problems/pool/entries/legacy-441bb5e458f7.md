---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-140303
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/lensing-4015463013cc/pml-go-factor-two.json
paper: Strong Gravitational Lensing of Gravitational Waves: A Review | https://doi.org/10.3390/universe9050200
kind: 反例
title_en: At source offset y = 3/2, the review’s constant magnification term for a point lens gives 17/30. The comparison formula gives 17/15, revealing a factor of two.
---

# 点质量透镜的源偏移 y = 3/2 时，综述的几何光学放大率常数项为 17/30，对读公式给出 17/15，两者相差两倍

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-441bb5e458f7/original.json) 中的 `draft.artifact`。

> Grespan 与 Biesiada 的引力波强透镜综述（Universe 9, 200, 2023，§3.1–3.2）与 Takahashi 和 Nakamura 2003 年预印本式 (18)–(21) 对读。点质量透镜的几何光学放大率在综述式 (31) 少了常数项的一半，y=3/2 给出 17/30 对 17/15。按 w=8πM_Lz f、Δt=4M_Lz ΔT（G=c=1，Δt 为鞍点减极小点），式 (30)、(41) 的相位应为 exp(iwΔT)。奇异等温球的式 (37) 若采用式 (36) 相同的时间零点，前因子须为 exp[iw(y²/2+y+1/2)]，且复幂取 e^(−iπn/4) 分支。只测 |F|² 无法检验公共相位。另给出理想化模型简并。在两像几何光学下只测通量比 r∈(0,1) 与正时延，改变源偏移和质量可使两模型匹配。等温球两像的绝对放大率均为点质量模型的两倍。只有源距离、未透镜振幅和取向等已独立约束时，才可用绝对振幅区分。给定匹配例的七个波动光学采样点出现非常数比值，未评估可探测性。该记录为原文反例、代数推导与数值测试，不含形式化证明。

## 依据

- [Strong Gravitational Lensing of Gravitational Waves: A Review](https://doi.org/10.3390/universe9050200)
- [原投稿 #199](https://github.com/Ephemeral6/OpenSciLang/pull/199) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/lensing-4015463013cc/pml-go-factor-two.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
