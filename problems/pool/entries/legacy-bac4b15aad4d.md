---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143159
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-590de83f895b/net-norm-eta-domain.json
paper: Irrigation Effect on Evapotranspiration (in Absheron) | https://doi.org/10.33619/2414-2948/60/21
kind: 提案
title_en: Daily means times duration conflict with totals in 22 of 137 irrigation records after allowing for printed precision. The discrepancies alone cannot establish the correct values.
---

# 按显示精度给舍入留出余量后，137 行灌溉记录仍有 22 行的日均值乘天数与累计量不相容

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-bac4b15aad4d/original.json) 中的 `draft.artifact`。

> 选取是 p.181 式 (1) 净灌水定额 m=100·h·α·(β−βf) m3/ha，已给出整数化 Rattle 合约草案与正反例；原文的蒸散发只有由土壤含水量算出的实际蒸散发（суммарное испарение），没有潜在或参考蒸散发，所以任务探针只能落实到 ETa≥0 一侧。另外，表格内部算术检验对转录的 137 行按 |日均×天数−累计|&gt;0.05 m³/ha 筛出 23 行，改按显示精度筛查则为 22 行不相容，2013 年 I 处理生长季总量印为 74448,1，而各月合计为 7448,11，无法凭此指定正确值。

## 依据

- [Irrigation Effect on Evapotranspiration (in Absheron)](https://doi.org/10.33619/2414-2948/60/21)
- [原投稿 #217](https://github.com/Ephemeral6/OpenSciLang/pull/217) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-590de83f895b/net-norm-eta-domain.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
