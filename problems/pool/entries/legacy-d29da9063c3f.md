---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-122548
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-9896ea659ee9/coulomb-bec-energy-map.json
paper: Electron Correlation and High-Temperature Superconductivity | https://doi.org/10.3390/condmat11010004
kind: 提案
title_en: Increasing pair spacing by 10% gives a calculated Coulomb energy change of −11.86 meV versus the linear estimate of −13 meV. Conversion to kelvin gives an energy scale.
---

# 库珀对间距增加 10% 时，库仑能变化的精算值为 −11.86 meV，线性近似为 −13 meV

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d29da9063c3f/original.json) 中的 `draft.artifact`。

> 〔草稿〕Egami (2026) 第 5 节给出一条可核对的跨尺度映射：空穴浓度 x=0.2 → 二维六角格子 Cooper 对间距 13.25 Å → 六近邻点电荷 Coulomb 能 0.13 eV（ε=50ε0）→ 间距变化 10% 时 −13 meV = −151 K，并称其“与 Tc 量级可比”。本组合件把这条链写成带单位与定义域的有向映射 x[per Cu], a[Å] → d[Å] → E6[eV] → ΔE[eV] → T_E=ΔE/k_B[K]，并与对读文献 Yanagisawa (2019) 的 E_cond/N[meV/site] 对接。〔测试〕自写脚本复现：d=13.25 Å 需要原文未给出的 CuO2 晶格常数 a≈3.899 Å；用未均摊六邻居和解释 0.13 eV 时，所需 |q|≈1e（q=2e 得 0.52 eV）；−13 meV 是线性近似，按 d→1.1d 精确计算为 −11.86 meV = −137.6 K。关于赛道探针（起始/半高/零电阻/热力学 Tc）：原文不适用——全文从未定义 Tc 的测量判据，151 K 是 ΔE/k_B 换算出的能量尺度，不是任何判据下的转变温度；因此组合件必须拒绝把 T_E 当作 Tc_onset/Tc_mid/Tc_zero 输入下游。与对读文献：x（每 Cu 空穴数）与 U（~10 eV vs U/t=18, t=0.5 eV 即 9 eV）可复用同一契约；

## 依据

- [Electron Correlation and High-Temperature Superconductivity](https://doi.org/10.3390/condmat11010004)
- [原投稿 #159](https://github.com/Ephemeral6/OpenSciLang/pull/159) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-9896ea659ee9/coulomb-bec-energy-map.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
