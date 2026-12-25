---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083502
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-proof/contract-chain-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 基线电路库中契约的覆盖范围

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-94cd85bb17d0/original.json) 中的 `draft.artifact`。

> 对基线电路库做契约审计。项目运行 20261219T083506Z 已通过本地库构建，故意把第二个电阻换成第一个后，circuit 返回等式未能证明。若把被调函数的等式换成文中的宽松上界，调用点将缺少推导所需的等式。若规格和实现同时变化，则应分别检查规格是否符合物理关系、原证明项的类型和机器整数范围。本文列出的契约削弱、规格变体与新增锚点只作数学分析，均未构建。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #37](https://github.com/Ephemeral6/OpenSciLang/pull/37) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/circuit-proof/contract-chain-audit.json)。原作者列出的 17 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
