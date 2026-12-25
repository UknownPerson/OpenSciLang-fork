---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083509
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/split-voltage-vacuity.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 反例
---

# 三条自然数等式的约束范围

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f61afbac5e96/original.json) 中的 `draft.artifact`。

> lib.rt 的三条 ensures 都是对自然数的等式，没有空洞。proofs/Lib.antt 的两条引理却过弱：只要 voltage 对电阻可加，split_voltage 的陈述就成立。把规格和实现一起改成 voltage i r = r，再把 split_voltage 的证明从 mul-add 换成 refl，按源码推断全部义务仍可关闭（构建待跑）。这时 2 A、12 Ω、18 Ω 得到 30 V，正确值是 60 V。这是规格错，不是实现错，也不是物理前提失效。补三条引理可以把 voltage 唯一钉死为 i × r。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #50](https://github.com/Ephemeral6/OpenSciLang/pull/50) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/split-voltage-vacuity.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
