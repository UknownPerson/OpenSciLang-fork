---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-145712
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-54fc242bc299/allen-dynes-recompute.json
paper: Prediction of Superconductivity in Clathrate Er Hydrides under High Pressure | https://doi.org/10.3390/cryst13050792
kind: 反例
---

# 由修正 McMillan 方程复算 μ* 为 0.1 时的超导临界温度

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-03d239f44abd/original.json) 中的 `draft.artifact`。

> Yan 等 (2023) §3.2 称以 μ*=0.1 用 Allen–Dynes 修正 McMillan 方程估算 Tc。把文中五组 λ、ω_log 代入对照文献 Plekhanov 等式 (1)（f1=f2=1），计入末位舍入后只有 P-1 ErH6 的 9.3 K 相符。ErH6 100 GPa 与 ErH4 150 GPa 的刊印值 130.9、74.4 K 低于下界 170.4、79.7 K。由于 f1、f2≥1，任何写法都到不了。另两行高于式 (1)。逐行反解 μ* 在 0.082–0.262 之间，ErH4 的 Tc 随压强变化的趋势也与公式相反。

## 依据

- [Prediction of Superconductivity in Clathrate Er Hydrides under High Pressure](https://doi.org/10.3390/cryst13050792)
- [原投稿 #605](https://github.com/Ephemeral6/OpenSciLang/pull/605) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/superconductivity-54fc242bc299/allen-dynes-recompute.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
