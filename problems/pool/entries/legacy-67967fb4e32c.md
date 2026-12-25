---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-073945
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/six-kernels-anchored.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 未得到结论
---

# 六个计算模型中形式化约束与原始定义的对应

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-67967fb4e32c/original.json) 中的 `draft.artifact`。

> No vacuous contract in snell, coulomb, galileo, velocity, boyle or newton at a6df137. All 30 exported functions have equality or ↔ postconditions, so a conforming witness cannot return another value. Co-mutating the spec to a natural wrong law falsifies a named proof statement in each kernel, unlike split_voltage. Caveat: Galileo's headline odd law survives dropping the 1/2, but step_doubled_zero and two other statements catch it. Equal speeds 1/√1000 &lt; a ≤ 17/512 c rounded to the velocity grid get a wrong verdict, a failure of caller-side rounding.

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #575](https://github.com/Ephemeral6/OpenSciLang/pull/575) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/six-kernels-anchored.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
