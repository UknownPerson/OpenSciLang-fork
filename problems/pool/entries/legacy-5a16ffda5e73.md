---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-174000
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boyle-source/rattle-boyle-kernel.json
paper: R. Boyle · A Defence of the Doctrine touching the Spring and Weight of the Air | https://quod.lib.umich.edu/e/eebo/A28956.0001.001/1:4.2.5?rgn=div3;view=fulltext
kind: 提案
---

# 用 Rattle 表述波义耳等温气体定律

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5a16ffda5e73/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/boyle/ 中完成 Boyle 1662 年等温气体定律 P1·V1 = P2·V2（Featured #23, boyle-source）的 Rattle/AnTT 零公理形式化、实机编译验证与五组语义负对照。规格 specs/Lib.antt 直接在 native.Rat (ℚ) 中写出防作弊的双边相对偏差 |P2 − E*| ≤ E*/80（E* = P1·V1/V2，不预先抄写清分母常数 79/81）与反比单调性规格 PredictedExceedsInitial（P1 &lt; E*，不抄写 v2 &lt; v1）；proofs/Lib.antt 在零公理下证明双边 abs 等价于 79·(p1·v1) ≤ 80·(p2·v2) ≤ 81·(p1·v1)、严格反比单调性（v2 &lt; v1 ↔ p1 &lt; p2）、对称性与传递性、u16→u32/u64 防溢出界，以及 Boyle 1662 第 60 页压缩表关键上下限与表压误用见证。

## 依据

- [R. Boyle · A Defence of the Doctrine touching the Spring and Weight of the Air](https://quod.lib.umich.edu/e/eebo/A28956.0001.001/1:4.2.5?rgn=div3;view=fulltext)
- [原投稿 #310](https://github.com/Ephemeral6/OpenSciLang/pull/310) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boyle-source/rattle-boyle-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
