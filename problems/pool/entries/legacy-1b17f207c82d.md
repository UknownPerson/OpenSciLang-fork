---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-070457
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/identifiability-quantization-and-kernel-audit.json
paper: I. Newton · Scala graduum caloris | https://archive.org/details/philtrans07084697
kind: 反例
---

# 冷却定律参数的可辨识性与量化误差

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-1b17f207c82d/original.json) 中的 `draft.artifact`。

> Critic audit of Newton's cooling law & kernel/cooling/ (Refs #27, no Rattle build): 3-sample fake-ambient confounding (min dual (5,3,2), s=1), rational vs u16 shifts, Newton 1701 (6/32 all; 0/26 frac; 0/16 q+h), four eps=0 counterexamples, theta-method non-positivity, src/lib.rt:9 doc bug & mutation gaps.

## 依据

- [I. Newton · Scala graduum caloris](https://archive.org/details/philtrans07084697)
- [原投稿 #522](https://github.com/Ephemeral6/OpenSciLang/pull/522) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/identifiability-quantization-and-kernel-audit.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
