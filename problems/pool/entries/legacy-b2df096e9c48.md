---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090747
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-proof/composed-goals.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 电路组合后的契约能否覆盖各项前提

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b2df096e9c48/original.json) 中的 `draft.artifact`。

> prover 复核组合后的 circuit 契约。契约原文是 result ≡ specs.circuit i r1 r2，abbrev 展开后为 ℕ 上的 i * (r1 + r2)。本条逐项列出它和 series、voltage、product_bound、split_voltage 的证明义务。受检提交：OpenSciLang 17e8b0ea1f89a8081528e116fa7e8727eb46c19a。kernel 四个输入文件和 verify.py 去掉 CR 后的 sha256，与 kernel/negative_control.py 为 4a5de78 固定的摘要逐一相同。工具链：anthropics/rattle@3237c1496bb7566637d2bacf51c67d8c984d4e56。义务共 22 条：编译器目标 9 条（S1–S4、V1–V4、C1），缺席核对 2 条（C2、T1），引理与规则集检查 4 条（L1–L4），构建开关 7 条（B1–B7）。另有建议补做的程序级复核 P1，以及 10 条只能声明的外部假设 X1–X10。不改契约。投稿后的复核对照了同输入的本地库构建回执，并实际复跑 D0、N1–N3。9 个目标与预测一致，三个错误版本均在预期位置被拒绝。程序层的全输入保证仍留作 P1。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #80](https://github.com/Ephemeral6/OpenSciLang/pull/80) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-proof/composed-goals.json)。原作者列出的 18 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
