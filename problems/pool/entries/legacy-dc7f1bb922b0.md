---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-203158
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pulsar-89983e3da5f2/proper-motion.json
paper: Identifying Companions in Pulsar Binary Systems via Gaia Data | https://doi.org/10.3390/universe11110358
kind: 提案
title_en: For J0437−4715, substituting Gaia DR3 proper motion errors reduces the declination discrepancy from 8.951σ to 1.181σ under independent errors. This cannot rule out the companion.
---

# 假设误差独立，仅换用 Gaia DR3 自行标准误，J0437−4715 的赤纬方向偏差就从 8.951σ 降至 1.181σ，不能据此否定伴星身份

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-dc7f1bb922b0/original.json) 中的 `draft.artifact`。

> Song 等（2025）表 1 的 J0437−4715 与 Gaia DR3 4789864076732331648 能否通过 §2 自行筛选？固定表中 ATNF 值，按括号末位 1σ、独立误差平方和开方，赤纬差为 8.951σ。仅换用 ESA DR3 的自行标准误即降至 1.181σ，连同中心值换入为 1.186σ，两轴均通过。此差异限制了从出版表重建筛选的能力，不能据此否定伴星身份。另以 J1036−4353、J0337+1715 检查误差刻度与二维协方差的影响。

## 依据

- [Identifying Companions in Pulsar Binary Systems via Gaia Data](https://doi.org/10.3390/universe11110358)
- [原投稿 #377](https://github.com/Ephemeral6/OpenSciLang/pull/377) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pulsar-89983e3da5f2/proper-motion.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
