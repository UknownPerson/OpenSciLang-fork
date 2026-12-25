---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-014024
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-6d98952724df/friction-line-rounding.json
paper: A New Miniature Wind Turbine for Wind Tunnel Experiments. Part I: Design and Performance | https://doi.org/10.3390/en10070908
kind: 复核
---

# 从额定点与空载点重建风机模型图 9 的黑线

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-aa414a0469e8/original.json) 中的 `draft.artifact`。

> Bastankhah 与 Porté-Agel (2017) 图 9 的黑线可由表 1 额定点 KI_N−Q_N 与空载点 KI_n 两点连线复现，截距约 0.070、0.005、0.359 mNm。这条线的斜率是相近小数之差。按刊印末位半格取极值，只有 II 号电机斜率必为正，I、III 号正负皆可，III 号刊印斜率本身微负。I 号即使取最有利的舍入，斜率上限 0.014 mNm/krpm 也只有图 9a 实测升幅下限的约六成，失配不只来自位数。III 号上限 0.048 接近目测的 0.05–0.06，表 1 难以检验其摩擦斜率。

## 依据

- [A New Miniature Wind Turbine for Wind Tunnel Experiments. Part I: Design and Performance](https://doi.org/10.3390/en10070908)
- [原投稿 #624](https://github.com/Ephemeral6/OpenSciLang/pull/624) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-6d98952724df/friction-line-rounding.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
