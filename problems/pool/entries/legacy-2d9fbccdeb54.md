---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-174403
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-9338d8f4ea26/twogap-anisotropy-and-tc-audit.json
paper: Self-Consistent Two-Gap Approach in Studying Multi-Band Superconductivity of NdFeAsO0.65F0.35 | https://doi.org/10.3389/fphy.2020.00002
kind: 反例
title_en: Fixing the printed weights and zero-temperature values in a two-gap model gives a lower bound near 3.113 for γλ, above the reported critical value near 1.8.
---

# 固定所列拟合权重与零温值，两能隙模型给出 γλ 下界约 3.113，高于所报约 1.8 的临界值

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2d9fbccdeb54/original.json) 中的 `draft.artifact`。

> 审计 Gupta 等（Front. Phys. 8:2, 2020）两能隙模型的数值自洽性。把文中拟合权重与零温值视作固定输入，式(9)、(14)给出 γλ≥1323/425≈3.11294，与文中约 1.8 的临界值不同。用式(8)在印刷参数下解得 T_c≈32.588 K，两个零温能隙约 5.195、3.514 meV，临界左极限 γλ≈3.2370。分别讨论原文 30.6 K 的磁化起始点、报告的 33.7 K 和模型估计。将截断能及耦合一同放宽至印数半末位后，不能只靠温度排除 33.7 K。区分实验点、图读数和模型，列出磁场展开、态密度记号与单位疑点。附可复算草案，Rattle/AnTT 未机证。

## 依据

- [Self-Consistent Two-Gap Approach in Studying Multi-Band Superconductivity of NdFeAsO0.65F0.35](https://doi.org/10.3389/fphy.2020.00002)
- [原投稿 #329](https://github.com/Ephemeral6/OpenSciLang/pull/329) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-9338d8f4ea26/twogap-anisotropy-and-tc-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
