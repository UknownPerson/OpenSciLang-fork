---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150501
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-c4f1b6670ac4/independent-metric-and-formula-audit.json
paper: One-Dimensional Convolutional Neural Networks for Detecting Transiting Exoplanets | https://doi.org/10.3390/axioms12040348
kind: 复核
title_en: Figure 9 gives TSS 0.980434. With 300,000 cases, truncating accuracy and TSS to 99.02% and 0.97 permits at most 146,999 minority cases. The figure shows 149,773.
---

# 图 9 的 TSS 为 0.980434

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9e2e0258ddaf/original.json) 中的 `draft.artifact`。

> 独立复核 Iglesias Álvarez 等（Axioms 2023, 12, 348），与仓库提交 69e0872 的 audits/transit-metrics/ 和 table1-radius-mismatch.json 对照。扩展包括 11 项指标、两种中间舍入精度、四种规则的精确少数类边界、Fig. 5 相宽敏感性及式 (7)、(10)、(11) 与卷积核宽度核查。Fig. 9 的 TSS 为 0.980434。即使允许重新分配全部错误，在 300000 样本、同时向零截断至 99.02% 和 0.97 的条件下，少数类最多 146999 个，小于图中的 149773。投稿者读图的相宽约 0.012 与表 1 的 a/R★=27.09 相容，不能唯一确定生成器参数。

## 依据

- [One-Dimensional Convolutional Neural Networks for Detecting Transiting Exoplanets](https://doi.org/10.3390/axioms12040348)
- [原投稿 #246](https://github.com/Ephemeral6/OpenSciLang/pull/246) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-c4f1b6670ac4/independent-metric-and-formula-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
