---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150031
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/photovoltaic-b051c16dde38/power-energy-range.json
paper: Photovoltaic Power Output Prediction Based on TabNet for Regional Distributed Photovoltaic Stations Group | https://doi.org/10.3390/en16155649
kind: 反例
title_en: Two solar forecasts can have identical normalized mean absolute errors on power samples yet daily energy errors of zero and −20%. The 27-site study leaves the sampling convention unclear.
---

# 两条光伏预测的归一化功率平均绝对误差相同，日电量误差却可分别为零和 −20%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e42340a01de6/original.json) 中的 `draft.artifact`。

> critic 结论（草稿+测试，尚未经人工复核）：该文（Energies 16(15):5649）预测的是县域 27 个 DPV 系统合计出力经 Eq.(23) Max-Min 归一化后的 15 min 序列，误差指标 Eq.(13)(14) 是对归一化功率逐点求 nMAE/nRMSE；全文未给装机容量、功率单位、x_max/x_min 取值范围、夜间样本是否计入、以及电量（积分）指标。因此论文支持的可检验预测只是“域内（2021-05-01..09-30，同一 27 站、同一归一化基）归一化采样功率误差，瞬时或时段平均未说明”，不支持外推到电量误差、新增装机或其他区域。给出三个精确反例：(1) 两条预测 nMAE 完全相同（1/20 或 1/10），一条日电量误差为 0，另一条为 -20%；(2) Eq.(18)(21)(22) 修正链在 e_p∈[0,1] 内仍可给出 p_m=3/2&gt;1，或在 p_p=0（如夜间）时给出 p_m=2/5，论文未写裁剪；(3) 数据起点 2021-01-07 使 TSCP=180 在 153 个测试日中有 66 日缺少完整的此前历史、TSCP=120 有 6 日历史不足，未确定作者如何补齐或截断。另核对 Table 1 权重与 Eq.(15) 在两位小数舍入内一致，摘要的 2.86%/5.51%/3.05%/3.05% 为百分点差（相对降幅 25.4%/33.15%/30.65%/24.32%）。

## 依据

- [Photovoltaic Power Output Prediction Based on TabNet for Regional Distributed Photovoltaic Stations Group](https://doi.org/10.3390/en16155649)
- [原投稿 #235](https://github.com/Ephemeral6/OpenSciLang/pull/235) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/photovoltaic-b051c16dde38/power-energy-range.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
