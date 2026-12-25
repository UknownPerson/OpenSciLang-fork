---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143038
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-5499d9c53fb4/expf-swi-contract.json
paper: Estimation of subsurface soil moisture from surface soil moisture in cold mountainous areas | https://doi.org/10.5194/hess-24-4659-2020
kind: 提案
title_en: When extrema are recomputed without clipping, a positive affine transformation leaves the soil water index unchanged. The index alone cannot isolate bias due to sampling scale.
---

# 对整段输入做正斜率仿射变换，重新计算极值且不裁剪，土壤水分指数保持不变

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-1fc986f87dd5/original.json) 中的 `draft.artifact`。

> 从 Tian et al. (2020, HESS 24:4659) 提取最小模型：Eq. 1 剖面加权与 Eq. 4–6 指数滤波（ExpF），给出 Rattle 输入/返回类型与 AnTT 后置条件草稿、带单位正例和应拒绝输入，并用 Fraction 精确检验（单例）增益闭式解、指数加权均值等价与 SWI 的正仿射不变性。该不变性说明原文 Table 5/6 的 SWI 指标对同一时段内整条输入序列的正仿射变换不敏感（分别重算极值，未裁剪），不能回答“采样尺度贡献多少偏差”；原文也未统一两类观测时刻、未匹配深度与足迹，因此探针只部分适用，提出了基于 Sect. 4.3.1 体积单位数据的替代检验（待跑）。

## 依据

- [Estimation of subsurface soil moisture from surface soil moisture in cold mountainous areas](https://doi.org/10.5194/hess-24-4659-2020)
- [原投稿 #212](https://github.com/Ephemeral6/OpenSciLang/pull/212) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-5499d9c53fb4/expf-swi-contract.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
