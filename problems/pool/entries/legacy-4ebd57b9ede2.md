---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083500
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/series-proof/obligations-draft.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 串联计算的静态检查与未完成的构建

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4ebd57b9ede2/original.json) 中的 `draft.artifact`。

> 本机为 Windows 且无 WSL，无法构建 Rattle，本文不是证明。本文从 kernel/src/lib.rt 中 series 的契约逐条列出证明义务（扩位、u16 加法不溢出、后置条件与规格相等、circuit 调用时的组合义务），给出 AnTT 步骤草案，并指出残余风险：proofs/Lib.antt 的 default_tactic 只登记了乘法界 product_bound，没有加法界，series 的 u16 加法溢出义务能否由 auto 单独解掉未知；add-le-add h1 h2 只给出 r1 + r2 ≤ 255 + 255，从 255 + 255 到 510 需要数值归约或定义相等，这一步单独列为残余目标。引理名已对照固定版本上游 native.Nat 核实：le_trans 在第 491 行（不是 le-trans），add-le-add 在第 668 行，与 contributions/circuit-proof/goal-audit.json 的记录一致。另指出 proofs/Lib.antt 第 6 行未从 specs 导入 series，若要加 510 上界引理须先补导入；该上界引理即 contributions/series-model/shunt-boundary.json 拟议的 series_bound，本文只为它补证明草案，不另立新引理。数值对照：两个 255 Ω 得 510 Ω，需要 9 位，距 u16 上限还差 65025；全部 65536 对输入的 u16 和都等于自然数和；

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #34](https://github.com/Ephemeral6/OpenSciLang/pull/34) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/series-proof/obligations-draft.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
