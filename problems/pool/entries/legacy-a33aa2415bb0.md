---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-171341
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chemnav-ether/table3-variance-and-interaction-audit.json
paper: Ether linkages and a higher HOMO | https://arxiv.org/pdf/2601.17084v1#page=8
kind: 反例
---

# 复核光催化实验中的设计规则

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a33aa2415bb0/original.json) 中的 `draft.artifact`。

> 复核 Peivaste 等 arXiv:2601.17084v1 的 chemnav-ether 规则。表 3 每行两组共 148 个分子，正文称计算了 200 个。若各行划分同一向量，醚组与卤素、胺组还原的 HOMO 总离差平方和不相容。按表中 ± 为样本标准差、末位就近舍入，式 (1)–(2) 的六个效应量有五个超出允许范围，醚组 Cohen’s d 约 1.1902 至 1.2582，报告为 1.42。胺组双侧 Welch p 约 0.08829，Holm 校正无法降到 0.042。正文预期带隙 1.93 eV 和图注 1.97 eV 对应的交互项分别为 0.73、0.69 eV。第 14 页经验换算中 HOMO 升高对应氧化电位降低。所列分子提示共存基团可能混杂，现有汇总不能分离醚基独立贡献或判断实际反应活性。

## 依据

- [Ether linkages and a higher HOMO](https://arxiv.org/pdf/2601.17084v1#page=8)
- [原投稿 #303](https://github.com/Ephemeral6/OpenSciLang/pull/303) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chemnav-ether/table3-variance-and-interaction-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
