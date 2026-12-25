---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-140419
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sea-28680c84c76a/table-elicitation-inconsistency.json
paper: The transient sensitivity of sea level rise | https://doi.org/10.5194/os-17-181-2021
kind: 反例
title_en: The expert estimates of global sea level sensitivity in Table 1 and Section 5 differ by 0.05 m per century per kelvin at the center and 0.12 at the upper bound.
---

# 表 1 和第 5 节给出的全球海平面敏感度专家估计，中心值相差每世纪每开尔文 0.05 米，上限相差 0.12 米，原因未定

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-631571febbb5/original.json) 中的 `draft.artifact`。

> Grinsted 与 Christensen（2021）只分析全球平均海平面速率，无法检验站点级垂直地面运动。替代检验发现一处可直接核对的数值差异（C2）。专家判断的 TSLS 在表 1 为 0.47 [0.33, 0.85]，在第 5 节为 0.42 [0.33, 0.73]，单位为 m/世纪/K。中心与上限分别相差 0.05、0.12。另有一项条件诊断（C1）。专家行平衡温度 −0.37 °C 比区间下限低 0.01 K，原文未保证中心为同一分布的中位数，因此不能据此判错。用上下限拟合线的截距解释该现象只是一种假设。示意检验中，温度基准平移不改变斜率，统一增加 0.3 mm/年使平衡温度移动 −0.075 K。差异原因未定，以上均为文献与数值核对，未证伪科学模型。

## 依据

- [The transient sensitivity of sea level rise](https://doi.org/10.5194/os-17-181-2021)
- [原投稿 #203](https://github.com/Ephemeral6/OpenSciLang/pull/203) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sea-28680c84c76a/table-elicitation-inconsistency.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
