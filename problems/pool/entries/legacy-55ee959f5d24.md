---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090458
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-ecc05c6f35b1/split-generator-judge.json
paper: Automated Rediscovery of the Maxwell Equations | https://doi.org/10.3390/app9142899
kind: 提案
title_en: Alternating frequencies 100 and 137 eliminates four relations accepted on single-frequency samples. Two curl relations and two wave equations still pass the reconstructed detector’s threshold.
---

# 在重建的判定器中，交替使用频率 100 和 137 后，四条单频下入选的关系被拒绝

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-55ee959f5d24/original.json) 中的 `draft.artifact`。

> 将 TheoSea 的候选生成和观测判定分开。在固定样本且各列不触及绝对置零阈值时，正比例换标不改变归一化后的奇异值比。按投稿重写的判定器，式 (6) 的远场截断使 ∇·E 一般非零，种子 2899 下其列范数为 1.59549×10⁻³²，乘 100 后越过 10⁻³⁰ 阈值。按表 1 转录的代价，单频观测使四条依赖频率的关系以 q=20 先于波动方程（q=38）入选。在交替使用 ω=100、137 的矢量样本上，这四条均被拒绝，两条旋度耦合关系和两条波动方程仍入选。混合频率实验没有检验两条散度关系，阈值接受也不代表精确恒等。

## 依据

- [Automated Rediscovery of the Maxwell Equations](https://doi.org/10.3390/app9142899)
- [原投稿 #79](https://github.com/Ephemeral6/OpenSciLang/pull/79) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-ecc05c6f35b1/split-generator-judge.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
