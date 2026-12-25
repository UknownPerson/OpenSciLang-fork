---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083500
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-compose/two-paths.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 串联电阻与电压降的组合顺序

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-59d7efa1248c/original.json) 中的 `draft.artifact`。

> 基线 circuit 先求串联电阻，再求压降。项目运行 20261219T083506Z 已通过本地库构建，唯一负对照是把第二个电阻换成第一个。本文提议新增 circuit_split，先求两个压降再相加。两条路径在 256³ 个整数输入的参考算术中相等，最终最大值为 130050 V，需要 17 位。分配律的反向可用 sym 表达。新增函数、反向引理、策略修改与第三个电阻的收窄实验尚未构建。若原始电阻为实数，先求和再取整的绝对误差不大于先各自取整再相加。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #35](https://github.com/Ephemeral6/OpenSciLang/pull/35) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-compose/two-paths.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
