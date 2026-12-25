---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143056
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-cf2ee7898327/rover-n0-theta-interface.json
paper: Multiscale soil moisture estimates using static and roving cosmic-ray soil moisture sensors | https://doi.org/10.5194/hess-21-6049-2017
kind: 提案
title_en: Multiplying mean calibration factors and counts gives a rover reference rate near 450 counts per minute. In the synthetic case, this lowers estimated volumetric moisture by about 0.03.
---

# 将平均标定系数乘以平均静态参考计数，得到移动仪器参考计数率约每分钟 450 次

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-dfc65d888467/original.json) 中的 `draft.artifact`。

> 把 McJannet et al. (2017) 的“静态 CRNS 标定 → rover 土壤水分”拆成两个接口：A 由并排计数把静态 N0（cph）换算为 rover N0（cpm，Table 1），B 为 Eq. (5) 计数→体积含水率，并逐项对齐单位、修正约定、极点和非负域。合成算例 θ = 0.3 m^3 m^-3 精确成立；8 类错误输入被拒绝。复算 Table 1 发现 2 Mar 2017 行的 scaling factor 印为 16.8，而 307.6/16.8 = 18.31；逐行 N0 取均值与把表底平均 k = 17.3 乘平均静态 N0 是两种算法，后者重算 rover N0 会得到约 450 cpm，在合成算例上使 θ 偏低约 0.03。与 Baatz et al. (2025) 对比：气压符号映射需确认，湿度参考值不同，同一 N0 不能跨约定复用。全部为草稿与数值测试；Rattle/AnTT 未构建（待跑），尚未经人工复核。

## 依据

- [Multiscale soil moisture estimates using static and roving cosmic-ray soil moisture sensors](https://doi.org/10.5194/hess-21-6049-2017)
- [原投稿 #213](https://github.com/Ephemeral6/OpenSciLang/pull/213) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-cf2ee7898327/rover-n0-theta-interface.json)。原作者列出的 13 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
