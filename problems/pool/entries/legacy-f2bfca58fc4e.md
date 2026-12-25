---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090243
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-909bd9449fc6/power-bank-cycle-life.json
paper: Comparative Life Cycle Assessment of Mobile Power Banks with Lithium-Ion Battery and Lithium-Ion Polymer Battery | https://doi.org/10.3390/su11195148
kind: 反例
title_en: Holding efficiency fixed, doubling LIPB lifetime from 500 to 1,000 cycles predicts 79.1 on the Figure 9a scale. The contributor reads 44.3, a gap of 34.8 points.
---

# 电池循环寿命加倍时，模型预测与图 9a 的读数相差 34.8 个点

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f2bfca58fc4e/original.json) 中的 `draft.artifact`。

> 条件性反例。Yang 等（2019）§2.4(1)(a) 改变循环寿命 T。按原文 1 Wh 交付电量为功能单位（FU），假设每台设备终生交付 Cn·0.8·T·η_d Wh，效率与其他参数固定，则每 FU 使用阶段损耗与 T 无关，生产和回收项按 T₀/T 缩放。按投稿者给出的图 9a 读数，两个用于校准的初始柱以外，四个测试柱中三个与模型相差约 1 个图轴百分点以内。LIPB 从 500 增至 1000 次时，净值读数为 44.3，模型为 79.1，差 −34.8 个图轴百分点，超过 5 点阈值。以初始净值 95.7 为分母，二者分别约为基线的 46.3% 和 82.6%。图 9b 的四个效率端点按稿内显示值与模型的比值差至多约 0.01。按表 1 转录值复算式 (1)，LIB、LIPB 各为 3.949、5.961 kWh，较 §3.1.1 报告值高 0.23%、3.49%。§3.2 文字称 LIB 寿命加倍后 GWP 增加 56%，与作者读图方向相反。使用 Hou 等（2022）表 2 做另一项敏感性检验，80% 容量阈值改按标称值计算，线性插值所得 30Q、50G 终点分别从 382.6、397.4 次移至 150.0、272.6 次。两文工况未对齐，不能互换寿命。

## 依据

- [Comparative Life Cycle Assessment of Mobile Power Banks with Lithium-Ion Battery and Lithium-Ion Polymer Battery](https://doi.org/10.3390/su11195148)
- [原投稿 #75](https://github.com/Ephemeral6/OpenSciLang/pull/75) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-909bd9449fc6/power-bank-cycle-life.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
