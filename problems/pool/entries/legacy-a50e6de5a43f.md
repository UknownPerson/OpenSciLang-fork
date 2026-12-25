---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083501
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-attack/self-heating.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law
kind: 反例
---

# 自热条件下恒定电阻假设的限制

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a50e6de5a43f/original.json) 中的 `draft.artifact`。

> 自热使“电阻为常数”的前提失效：Python 参考模型与规格一致（Rattle/AnTT 构建待跑），物理压降却随电流改变。铜、热阻 10 K/W、以 1% 为门槛，按 (i, r1, r2) 字典序的最小失效输入是 circuit(1, 0, 1)：K = 1 V，稳态约 1.0406 V，偏高 4.06%。同条件下 1 A、5 Ω 偏高 24.22%，K = 5 V 而稳态约 6.21 V。另给出一类非溢出的接口缺陷：先把小数电阻各自取整再求和，2 A、0.5 Ω、0.5 Ω 会得 0 V 或 4 V，真值 2 V。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law)
- [原投稿 #36](https://github.com/Ephemeral6/OpenSciLang/pull/36) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-attack/self-heating.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
