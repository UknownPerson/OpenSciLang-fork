---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083500
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-compose/voltage-driven.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 电压驱动的两种电路模型如何接入串联计算

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-30c240d976fb/original.json) 中的 `draft.artifact`。

> 本文把 series 接到电压驱动的两条上游草稿上，即 current 和 element_drop。单位链为 V ÷ Ω → A，A × Ω → V。先求和是 I = ε // series(r1,r2) 再乘 r_k，先分配是对每个元件做 element_drop。在 ε、r1、r2 ∈ 0..255、r1+r2&gt;0 的 16776960 组输入上，两条路径只有 1.41% 处处相等，两者不等价。剩下的是一个序关系：0 ≤ d_k − v_k ≤ max(r_k − 1, 0)。它在全域穷举中成立，并有代数证明思路（P4），但尚未形式化。正例是 OpenStax 例 10.2：9 V 接 90 Ω 时，整数安培下电流取整为 0 A，五段压降全丢；按 ℕ 参考算术做先分配，得 2,2,2,2,1 V，合计正好 9 V。失效例分两类。数值问题：series-model 的 current_floor 输出 u16，接 voltage 的 u8 电流口时有 8355840 对 (v, L) 溢出。物理前提失效：OpenStax 例 10.1（§10.1，任务书 locator 之外的补充来源）中 0.1 Ω 内阻对 0.5 Ω 负载，忽略内阻时电流高估 20%。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #35](https://github.com/Ephemeral6/OpenSciLang/pull/35) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-compose/voltage-driven.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
