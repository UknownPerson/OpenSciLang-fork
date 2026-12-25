---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090006
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/fracture-c2c713774cb1/koiter-eq3-scaling.json
paper: Review of Experimental, Theoretical and Numerical Advances in Multi-Crack Fracture Mechanics | https://doi.org/10.3390/math12243881
kind: 提案
title_en: A proposed crack energy model predicts nominal failure stress proportional to λ^(−1/2) under geometric scaling at fixed material threshold. The original Koiter formula remains unchecked.
---

# 拟议裂纹能量模型中，几何相似且材料阈值固定时，名义破坏应力随尺度 λ 按 λ^(−1/2) 变化

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-fd01db3d8533/original.json) 中的 `draft.artifact`。

> 综述第 3 节式 (3)、(6)–(9) 使用裂纹尺寸及间距，未由这些式子得到有限试件宽度 W 的修正。若把式 (3) 的余弦宗量读作 πb/(2c)，在 b/c=2 时实对数无定义。另提出符合单裂纹极限的候选能量式。该模型下固定 c/d、材料阈值与几何相似性时，名义破坏应力随尺度 λ 按 λ^(−1/2) 变化。未核定 Koiter 原式。

## 依据

- [Review of Experimental, Theoretical and Numerical Advances in Multi-Crack Fracture Mechanics](https://doi.org/10.3390/math12243881)
- [原投稿 #64](https://github.com/Ephemeral6/OpenSciLang/pull/64) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/fracture-c2c713774cb1/koiter-eq3-scaling.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
