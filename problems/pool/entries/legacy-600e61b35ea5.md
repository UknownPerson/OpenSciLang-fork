---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133209
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-4f1f70f537d1/transit-depth-radius-scaling.json
paper: The Grand Challenges of Exoplanets | https://doi.org/10.3389/fspas.2020.00010
kind: 提案
title_en: At fixed transit depth, host and dilution, a 10% stellar radius overestimate raises the inferred planet radius by 10%. At fixed mass, surface gravity falls to 100/121 of its original value.
---

# 固定凌星深度、宿主和稀释比，恒星半径高估 10% 会让行星半径也高估 10%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-600e61b35ea5/original.json) 中的 `draft.artifact`。

> 原文 §3 用文字给出凌星深度等于行星与恒星面积比，§4.3 给出 g 依赖 M_planet/R_planet^2。据此提出最小模型 R_p = R* sqrt(δ(1+F_c/F*))，并写出 Rattle 签名与 AnTT 后置条件草稿。精确有理数检验显示：固定观测深度、宿主身份和稀释比，R* 偏 +10% 时 R_p 恰好偏 +10%，固定质量时 g 变为 100/121 倍；忽略一颗等亮伴星会使 R_p 低估为 1/sqrt2 倍。Rattle/AnTT 部分未构建（待跑）。

## 依据

- [The Grand Challenges of Exoplanets](https://doi.org/10.3389/fspas.2020.00010)
- [原投稿 #189](https://github.com/Ephemeral6/OpenSciLang/pull/189) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-4f1f70f537d1/transit-depth-radius-scaling.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
