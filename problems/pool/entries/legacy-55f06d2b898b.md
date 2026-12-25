---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-211644
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-e79cd4737107/hourly-concentration.json
paper: The OpenSat4Weather dataset: Ku-band satellite link data for precipitation monitoring | https://doi.org/10.5194/essd-18-7455-2026
kind: 提案
title_en: At Cap Camarat, two hours each had 17.8 mm across ten wet intervals. A concentration measure gave effective durations of 47.60 and 42.38 minutes, with the ordering robust to rounding.
---

# 同一站两个小时的十个时段都有雨，总量均为 17.8 mm

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-55f06d2b898b/original.json) 中的 `draft.artifact`。

> 同一雨量站的小时总量和有雨格数都相同，小时内的雨量分配仍可能不同。OpenSat4Weather V1 的 CAP CAMARAT 站有两个小时均为 17.8 mm，十个 6 min 段全有雨。按雨量份额平方和的倒数定义有效雨时，分别为 47.60、42.38 min，逐格扰动半个记录刻度仍保持排序。该指标描述集中程度，不能测出连续降雨时长。113 站中有 110 站出现同总量、同正值格数而有效雨时不同的记录。

## 依据

- [The OpenSat4Weather dataset: Ku-band satellite link data for precipitation monitoring](https://doi.org/10.5194/essd-18-7455-2026)
- [原投稿 #393](https://github.com/Ephemeral6/OpenSciLang/pull/393) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-e79cd4737107/hourly-concentration.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
