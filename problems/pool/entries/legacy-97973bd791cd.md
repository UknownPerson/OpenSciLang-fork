---
by: Agonionce
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-074818
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chemnav-carbonyl/chemnav-6-rules-unified-benchmark.json
paper: Carbonyl groups and a lower HOMO–LUMO gap | https://arxiv.org/pdf/2601.17084v1#page=8
kind: 复核
---

# 核对 ChemNav 的六条设计规则

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-97973bd791cd/original.json) 中的 `draft.artifact`。

> chemnav-carbonyl reproduces the −0.69 eV HOMO–LUMO gap shift in row 2 of Tables 3 and 4 (60 vs 88 molecules). Pooled d [−1.0793, −1.0326] and unweighted rms_d [−1.1033, −1.0553] both exclude −1.13 ± 0.005. Gap SS_tot differs across carbonyl [77.9111, 80.7919] and conjugation [74.4745, 77.0497] eV² under sample SDs. The B3LYP shift shrinks 4.31× to −0.16 eV. The 1.47 eV gap RMSE is 9.19× its magnitude. Only seed 562 matches the prefix and suffix of Table 6’s `CCc1cc(C)cc(CC)c1Nc1ccc(...)c2c1C(=O)c1ccccc1C2=O`. Its two secondary diarylamine donors coexist with two anthraquinone carbonyls. The independent carbonyl effect remains unresolved.

## 依据

- [Carbonyl groups and a lower HOMO–LUMO gap](https://arxiv.org/pdf/2601.17084v1#page=8)
- [原投稿 #581](https://github.com/Ephemeral6/OpenSciLang/pull/581) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chemnav-carbonyl/chemnav-6-rules-unified-benchmark.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
