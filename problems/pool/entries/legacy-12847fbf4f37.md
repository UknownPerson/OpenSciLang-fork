---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-081633
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-133c0a1a956f/sobol-input-ranges.json
paper: GAIA: A New Formula for Reference Evapotranspiration | https://doi.org/10.3390/atmos15121465
kind: 反例
---

# 输入独立时由线性系数和方差复算 GAIA 模型的 Sobol 指数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-12847fbf4f37/original.json) 中的 `draft.artifact`。

> GAIA 式 (7) 对 T、RH、Ra 是线性的，输入独立时一阶 Sobol 指数等于 bᵢ²Var xᵢ / Var f。T 与 RH 两项之比和 Ra 的取法无关：按 §2.4 的区间（T 1.63–46.97 °C、RH 0–100%）同形取样得 0.428，表 3 的 0.147/0.715 却只有 0.206。由纬度 33–41° 和全年日序算 Ra，复算 S1 为 (0.223, 0.521, 0.255)，Monte Carlo 结果一致。表 3 的值与文中所写设置不符，可能源于未说明的取样分布、估计误差或实现差异。式 (7) 在同一输入盒内可低至 −2.35 mm/d。

## 依据

- [GAIA: A New Formula for Reference Evapotranspiration](https://doi.org/10.3390/atmos15121465)
- [原投稿 #578](https://github.com/Ephemeral6/OpenSciLang/pull/578) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-133c0a1a956f/sobol-input-ranges.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
