---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090006
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-641d637d613b/gaussian-norm-budget.json
paper: The Time-Dependent Schrödinger Equation, Riccati Equation, and Airy Functions | https://doi.org/10.3390/physics7020019
kind: 未得到结论
title_en: For the chosen Gaussian initial condition, three numerical cases preserve the squared norm. Adding an imaginary potential or loss makes it decrease. General self-adjointness remains unproved.
---

# 指定高斯初值下，三组算例在数值精度内保持平方范数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-450b1224d4ce/original.json) 中的 `draft.artifact`。

> 原文式 (56)、(85) 的归一化讨论没有给出耗散对照。对指定高斯初值，P0–P2 在数值精度内保持平方范数，加入虚势或损耗后的 P3、P4 随时间下降。P5 的高斯可积条件在 t = 1.9603 至 1.9604 间失效。复势和损耗均为本文扩展，这组算例不证明一般自伴性或其必要性。

## 依据

- [The Time-Dependent Schrödinger Equation, Riccati Equation, and Airy Functions](https://doi.org/10.3390/physics7020019)
- [原投稿 #63](https://github.com/Ephemeral6/OpenSciLang/pull/63) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-641d637d613b/gaussian-norm-budget.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
