---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130146
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ferro-a71373741ebd/pyro-fringe-compose.json
paper: Polarization Coupling between Ferroelectric Liquids and Ferroelectric Solids: Effects of the Fringing Field Profile | https://doi.org/10.3390/cryst14050425
kind: 提案
title_en: Converting the two fringe fields in Figure 1 from V/cm to V/m gives values about ten times smaller than those in the text. Only cooling steps are available.
---

# 将图 1 两个边缘场强从伏每厘米换算为伏每米，所得值约为正文的十分之一

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-15d8acbd7378/original.json) 中的 `draft.artifact`。

> 〔草稿〕把原文 p.2 第 2 节与 p.4 第 3 节的定性链条“LN 热释电充电 → 边缘场”拆成两个接口：A pyro_charge(p[C m^-2 K^-1], ΔT[K]) → σ_LN[C m^-2]（前提：两时长均为有限正数，自设 10·t_ramp &lt; t_relax），B fringe_field(σ_LN[C m^-2], f[1]) → E_ff[V m^-1] = f·σ_LN/ε0（前提：0&lt;f&lt;1，f 为单片几何因子）。〔测试〕合成算例 p=1e-3、ΔT=-5 K、f=1e-3 给出 σ=-0.5 µC/cm²、E_ff≈-5.65×10^5 V/m，此为单片尺度估计，不能据此裁定双片场值。原版两个越界输入（斜坡慢于弛豫、f=1）被拒。同时发现原文单位不自洽：图 1 题注写 |Eff|max = 843 V/cm（=8.43×10^4 V/m）与 321 V/cm，正文写 8.4×10^5 V/m 与 3.2×10^5 V/m，两组相差约 10 倍。任务建议的“同一场强下上行支与下行支比较”在本文不适用：本文只有降温阶梯，没有升温支、没有场扫描或 P–E 回线；替代检验为在 NF 窗口内做同幅升/降温阶梯，比较同一温度下的失稳事件。与对照文献（HfO2 FeFET，仅读到摘要）比较：两文的“coupling”变量定义不同，不能复用同一契约。

## 依据

- [Polarization Coupling between Ferroelectric Liquids and Ferroelectric Solids: Effects of the Fringing Field Profile](https://doi.org/10.3390/cryst14050425)
- [原投稿 #172](https://github.com/Ephemeral6/OpenSciLang/pull/172) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ferro-a71373741ebd/pyro-fringe-compose.json)。原作者列出的 13 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
