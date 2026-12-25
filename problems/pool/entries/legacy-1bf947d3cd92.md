---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-144411
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/photovoltaic-218f3582086d/wattage-scaling.json
paper: Efficiency Ranking of Photovoltaic Microinverters and Energy Yield Estimations for Photovoltaic Balcony Power Plants | https://doi.org/10.3390/en17225551
kind: 提案
---

# 表 4 各光伏配置与基准日发电量的回归方向

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-1bf947d3cd92/original.json) 中的 `draft.artifact`。

> Krauter 和 Bendfeld 表 4 用 y=ax+b，把各配置的日发电量 y 映射到 Enphase M215 配单块 215 Wp 组件的参考日发电量 x。Deye Sun 600 G3 和 Envertech EVT 560 各有 2×215 与 2×360 Wp 两行。在图 10–11 覆盖的 x≈110–1510 Wh 内，把 2×215 行按 360/215 缩放，晴天端误差不超过 1.7%，阴天端分别为 +3.4% 和 −7.9%。截距不随瓦数成比例。单一固定日损耗也解释不了这两对数据。系数应限于实测配置和拟合区间使用。

## 依据

- [Efficiency Ranking of Photovoltaic Microinverters and Energy Yield Estimations for Photovoltaic Balcony Power Plants](https://doi.org/10.3390/en17225551)
- [原投稿 #600](https://github.com/Ephemeral6/OpenSciLang/pull/600) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/photovoltaic-218f3582086d/wattage-scaling.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
