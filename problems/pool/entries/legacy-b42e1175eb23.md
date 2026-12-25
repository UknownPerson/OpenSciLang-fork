---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130040
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-ecc31f93e6bf/normalization-gap.json
paper: Perspective of graphene-based electronic devices: Graphene synthesis and diverse applications | https://doi.org/10.1063/1.5054823
kind: 未得到结论
title_en: Neither graphene review supplies comparable layer counts and normalization. The cited mobility of 350,000 cm²/(V·s) traces to holes in one low-temperature, encapsulated sample.
---

# 两篇石墨烯综述缺乏可对齐的层数与归一化信息

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b42e1175eb23/original.json) 中的 `draft.artifact`。

> 〔草稿·reader〕已读 Yang, Hu, Yu, APL Mater. 7, 020901 (2019) 出版版全文（AIP article-minimal HTML）与对读文献 Wang, Zhao, Liu, Guo, Biosensors 12(2), 55 (2022) 全文（MDPI htm）。结论：两文都没有公式和数据表，也没有一个同时写明层数和归一化方式（单位面积或单位体积）的可观测量，因此所列数据不足以在相同层数和归一化口径下比较。不兼容证据：APL 提到单层薄膜生产技术，但未将产能或器件迁移率绑定到单层。 Biosensors 文明确 LIG “only generates multilayer graphene” 且为 “continuous 3D porous graphene structures”，没有给出厚度、层数或任何面电阻、电导率数值。APL 文自身也有引用时丢失的前提：迁移率 10 000、2000、3 50 000 cm2 V−1 s−1 三个数都没写层数、基底和温度。已回查 3 50 000 的出处 ref 49（Banszerus et al., Sci. Adv. 1, e1500222 (2015)，PMC4646786）：原文 350,000 是另一个样品的空穴迁移率（同一样品电子为 320,000），器件是从铜上干法拾取、hBN 封装的 Hall bar，在低温下测得；Fig. 3A 所示样品在 T = 1.6 K 下为 110,000 和 145,000。

## 依据

- [Perspective of graphene-based electronic devices: Graphene synthesis and diverse applications](https://doi.org/10.1063/1.5054823)
- [原投稿 #166](https://github.com/Ephemeral6/OpenSciLang/pull/166) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-ecc31f93e6bf/normalization-gap.json)。原作者列出的 17 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
