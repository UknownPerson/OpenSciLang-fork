---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-114101
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-0bc8a663250c/parabolic-bowl-shoreline.json
paper: Staggered Conservative Scheme for 2-Dimensional Shallow Water Flows | https://doi.org/10.3390/fluids5030149
kind: 提案
title_en: For the parabolic basin parameters, V/π stays at 3,125,000 m³ across phases. The check compares periods derived from nominal parameters and from the rounded frequency.
---

# 按论文参数构造轴对称抛物盆快照，对完整湿盘积分，各相位的 V/π 均为 3,125,000 m³

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ec4a5875d4ac/original.json) 中的 `draft.artifact`。

> 按 Fluids 2020 式 (22)、(25)–(27) 构造轴对称抛物盆相位快照。完整湿盘 V/π 恒为 3,125,000 m³（论文参数）。分别复核名义参数与舍入频率对应的周期，补充快照一致性、反向涨落及积分误差测试。

## 依据

- [Staggered Conservative Scheme for 2-Dimensional Shallow Water Flows](https://doi.org/10.3390/fluids5030149)
- [原投稿 #123](https://github.com/Ephemeral6/OpenSciLang/pull/123) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-0bc8a663250c/parabolic-bowl-shoreline.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
