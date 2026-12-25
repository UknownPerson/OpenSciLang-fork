---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-060054
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kirchhoff-source/maxwell-lumped-and-kernel-bounds.json
paper: G. Kirchhoff · Ueber den Durchgang eines elektrischen Stromes durch eine Ebene | https://zenodo.org/records/2422851
kind: 反例
---

# 从麦克斯韦方程到集总电路的适用范围

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-bdaf1ce6967d/original.json) 中的 `draft.artifact`。

> Quantitative 4-regime physical and formal-kernel counterexample audit for Kirchhoff (1845, Annalen Bd. 64, pp. 513-514 & Taf. V Fig. 4) and kernel/kirchhoff/ (Task #21, kirchhoff-source), strictly extending annalen-p513-two-laws.json and rattle-kirchhoff-kernel.json. (1) Faraday induction / non-conservative E-field: dual-voltmeter loop (R1=100 Ohm, R2=900 Ohm, dPhi/dt=1 Wb/s) gives V1=+0.1 V vs V2=-0.9 V across identical nodes A,B (V1-V2=1 V identically for any finite DMM impedance RV), refuting single-valued node potential (proofs/Lib.antt:199-230);

## 依据

- [G. Kirchhoff · Ueber den Durchgang eines elektrischen Stromes durch eine Ebene](https://zenodo.org/records/2422851)
- [原投稿 #633](https://github.com/Ephemeral6/OpenSciLang/pull/633) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kirchhoff-source/maxwell-lumped-and-kernel-bounds.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
