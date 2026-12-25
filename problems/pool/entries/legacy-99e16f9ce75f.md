---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-085914
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-c4f1b6670ac4/table1-radius-mismatch.json
paper: One-Dimensional Convolutional Neural Networks for Detecting Transiting Exoplanets | https://doi.org/10.3390/axioms12040348
kind: 反例
title_en: Replacing the tabulated stellar radius with the value from equation (9) changes the central transit duration from 2.649 to 6.743 hours. One example cannot identify the simulator’s actual inputs.
---

# 把表列恒星半径换成式（9）的估值，中心凌星时长从 2.649 小时变为 6.743 小时

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-99e16f9ce75f/original.json) 中的 `draft.artifact`。

> 论文的 CNN 输出凌星分类，不能直接评估参数反演误差。出版社式 (8) 显示 4π，原稿计算用标准 4π²。按后者与表 1 的 R★ = 1，a/R★ ≈ 27.098，接近表值 27.09。若另套式 (9)，R★ ≈ 2.542，a/R★ ≈ 10.659，中心凌星时长从 2.649 h 变为 6.743 h。单个示例不足以推断生成器实际实现。

## 依据

- [One-Dimensional Convolutional Neural Networks for Detecting Transiting Exoplanets](https://doi.org/10.3390/axioms12040348)
- [原投稿 #62](https://github.com/Ephemeral6/OpenSciLang/pull/62) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-c4f1b6670ac4/table1-radius-mismatch.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
