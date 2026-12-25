---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-122536
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-10cd8e6dbfc2/bcs-eq1-thermo-tc-bracket.json
paper: Multiband Superconductivity, Polarons, Jahn-Teller Polarons, Heterogeneity, and High-Temperature Superconductivity | https://doi.org/10.3390/condmat9040056
kind: 提案
title_en: The proposed weak-coupling BCS calculation bounds the temperature where the mean-field gap vanishes. Matching that temperature to resistive onset, midpoint or zero resistance requires additional criteria.
---

# 弱耦合 BCS 计算草案为平均场能隙消失温度给出毫开尔文上下界

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c21aa80b48ac/original.json) 中的 `draft.artifact`。

> 从原文 Section 1 的 Eq.(1)（弱耦合 BCS：Tc = 1.13 Θ_D exp[−1/(N(E_F)V*)]）提取最小模型，给出只用整数的毫开尔文上下界括号、定义域、正例与应拒绝输入，以及 Rattle/AnTT 草案（未构建）。关于建议检验：全文没有区分起始、半高、零电阻或热力学 Tc 的段落；Eq.(1) 与 Figure 9 的 Tc 都是平均场能隙消失温度，因此本稿只接受 thermodynamic 标签，电阻类判据一律拒绝，这一项建议检验在本文中不适用。 维护者补改限定两项输入均为非布尔整数，并把上取整的加法计入 u128 边界。

## 依据

- [Multiband Superconductivity, Polarons, Jahn-Teller Polarons, Heterogeneity, and High-Temperature Superconductivity](https://doi.org/10.3390/condmat9040056)
- [原投稿 #157](https://github.com/Ephemeral6/OpenSciLang/pull/157) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-10cd8e6dbfc2/bcs-eq1-thermo-tc-bracket.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
