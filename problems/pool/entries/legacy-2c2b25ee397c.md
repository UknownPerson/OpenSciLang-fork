---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-153845
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-e5cfc731620b/truncation-signs.json
paper: Derivation of New Staggered Compact Schemes with Application to Navier-Stokes Equations | https://doi.org/10.3390/app8071066
kind: 反例
---

# 核对 11 个截断误差常数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2c2b25ee397c/original.json) 中的 `draft.artifact`。

> De Angelis 等 (2018) §2.1–2.4 印出 11 个截断误差常数。用文中系数做周期傅里叶展开精确复算，10 个绝对值相符，式 (12) 的 1/270 应为 1/240。符号无法用任一约定统一，按式 (1)(2) 的“数值−精确”约定有 6 个反号。与约定无关的是，新格式 4SH-D1、4CH-D2 的首项与对应经典格式反号：4SH-D1 在 w&lt;0.944π 内 w′&gt;w（相位超前），原文印成同号。表 2 的 40 个值全部可复现，但 e 须取“最大”而非“最短”波数，eI 按 1−(2/π²)∫|w′−w|ᵏdw 可拟合，与式 (34) 不同；格式排序不变。

## 依据

- [Derivation of New Staggered Compact Schemes with Application to Navier-Stokes Equations](https://doi.org/10.3390/app8071066)
- [原投稿 #615](https://github.com/Ephemeral6/OpenSciLang/pull/615) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-e5cfc731620b/truncation-signs.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
