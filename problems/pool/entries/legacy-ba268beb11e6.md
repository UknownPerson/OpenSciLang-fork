---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150115
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-169e4009e545/cycle-class-split.json
paper: Lithium-Ion Battery Life Prediction Using Deep Transfer Learning | https://doi.org/10.3390/batteries10120434
kind: 反例
title_en: If the battery results share one evaluation set, the reported class error rates imply recalls of roughly 75% to 98.33%. Table 2 lists 100.0% for all four classes.
---

# 若电池分类结果来自同一评估集，按正文各类错分率推得的召回率约为 75% 至 98.33%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ba268beb11e6/original.json) 中的 `draft.artifact`。

> 〔测试 + 草稿，维护者修订〕原文按循环序号分四类，仅披露 80/20 划分，未证明跨电池或时间外推。若正文所报按真实类别计算的错分率与 Table 2 来自同一评估，四个 recall 应约为 92.5%、98.33%、87.5%、75%，表中均为 100.0%。直接把打印的 100.0% 当精确值会多报冲突。Method I Group 4 按正文得 AE 75，按投稿者对 Fig. 10a 的读法得 140.625。Eq.16 对正确分类记 0，实际中点误差可达 500 循环。对照 NASA 研究的 1.44 A·h 失效阈值与时序划分不能直接套用。

## 依据

- [Lithium-Ion Battery Life Prediction Using Deep Transfer Learning](https://doi.org/10.3390/batteries10120434)
- [原投稿 #238](https://github.com/Ephemeral6/OpenSciLang/pull/238) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-169e4009e545/cycle-class-split.json)。原作者列出的 16 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
