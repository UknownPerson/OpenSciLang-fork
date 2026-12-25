---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143126
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-a33374363f62/sdii-duration-contract.json
paper: Evaluation of Satellite-Based Precipitation Datasets to Reproduce Extreme Precipitation Indices and Regionalization of Extreme Precipitation Regimes: The Case of Ecuador | https://doi.org/10.3390/cli14120259
kind: 提案
title_en: Spreading 100 mm across one to 100 wet days reduces mean wet-day intensity from 100 to 1 mm/day. Two hundred days of 0.5 mm leave that intensity undefined.
---

# 同样年降水 100 mm，分布在 1 到 100 个湿日时，湿日平均强度从每天 100 mm 降至 1 mm

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-fcd9eda19e53/original.json) 中的 `draft.artifact`。

> 草稿：从 Climate 2026, 14(12), 259 的 Table 3 抽取最小模型——单个日历年逐日降水 (mm/day) → ETCCDI 指数向量，核心关系 SDII = PRCPTOT / R1mm（湿日阈值 PRCP ≥ 1 mm）。给出 Rattle 函数与 requires/ensures 草案（未构建，待跑）、带单位正例和拒绝输入。测试：同为 100 mm 年累计、持续 1/2/5/10/100 天的序列 PRCPTOT 全同，SDII 从 100 降到 1 mm/day，Rx1day/Rx5day/R*mm/CWD 区分持续时间；200 天×0.5 mm 的年 PRCPTOT=0、SDII 未定义；反例表明 Rx5day ≤ PRCPTOT 不能作后置条件。对读 ref-46ff7a793ef2：其湿日写作 'exceeds 1 mm'（字面严格 &gt;）且产品为月尺度，须核对阈值与总量定义才能复用年统计；若月量为湿日总量且有兼容湿日数，还能汇算 SDII。

## 依据

- [Evaluation of Satellite-Based Precipitation Datasets to Reproduce Extreme Precipitation Indices and Regionalization of Extreme Precipitation Regimes: The Case of Ecuador](https://doi.org/10.3390/cli14120259)
- [原投稿 #215](https://github.com/Ephemeral6/OpenSciLang/pull/215) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rain-a33374363f62/sdii-duration-contract.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
