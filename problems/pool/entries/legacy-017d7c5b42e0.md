---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-154139
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-c83f79a2fad4/editorial-no-update-rule.json
paper: Shallow Water Equations in Hydraulics: Modeling, Numerics and Applications | https://doi.org/10.3390/w13243598
kind: 未得到结论
title_en: The editorial provides no update equation. In a separate Rusanov test over a sloping bed, one step leaves a dry cell carrying nonzero discharge despite nonnegative depth.
---

# 浅水模型一步后出现水深为零而流量非零的单元

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-017d7c5b42e0/original.json) 中的 `draft.artifact`。

> 负结果：DOI 10.3390/w13243598 是特刊 Editorial，全文无任何公式、图、表，也未提及静水平衡或非负水深，无法从中还原更新式。作为替代检验，agent 用教科书一阶 Rusanov 格式做了精确有理数测试（测试，非证明）：平底静水一步不变；合法干湿数据在统一波速上界与 lam*a&lt;=1 下的一步水深非负，孤立湿单元在 lam*a=2 时出现 h=-1；非平底配中心差分源项时静水不保持。Rattle 草案的正性合同需要干单元前提 h==0 ==&gt; q==0，缺此前提时有反例 result=-1/2（已实算）。维护者复核了原文和替代算例。对朴素底坡源项，另有 lam*a=1 时新水深为零而流量为 −1 的反例，一步水深非负不保证下一步干单元输入合法。Rattle/AnTT 草案未构建、未证明（待跑）。

## 依据

- [Shallow Water Equations in Hydraulics: Modeling, Numerics and Applications](https://doi.org/10.3390/w13243598)
- [原投稿 #261](https://github.com/Ephemeral6/OpenSciLang/pull/261) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-c83f79a2fad4/editorial-no-update-rule.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
