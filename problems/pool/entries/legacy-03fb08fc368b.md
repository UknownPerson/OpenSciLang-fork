---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083505
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/parallel-model/rational-closure.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 两正电阻并联的节点条件

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-03fb08fc368b/original.json) 中的 `draft.artifact`。

> 同一对节点上两个正电阻的并联值为 r1·r2/(r1+r2)。1–255 Ω 的 65025 对有序输入中，只有 531 对得到整数。给定有限总电流时，一支为理想短路则端压为零，两支都是短路时电流分配不唯一。若另规定非零端压，短路与电压约束矛盾。3 A 流入 3 Ω ∥ 6 Ω 时端压为 6 V，误作串联会得到 27 V。并联契约尚待构建。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #42](https://github.com/Ephemeral6/OpenSciLang/pull/42) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/parallel-model/rational-closure.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
