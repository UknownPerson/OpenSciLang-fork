---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-213605
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-87e8903aab2a/drag-slope.json
paper: Along-Wind Aerodynamic Damping of Wind Turbine Towers: Determination by Wind Tunnel Tests and Impact on Tower Lifetime | https://doi.org/10.3390/en15061984
kind: 反例
title_en: Two wind speeds give the same drag coefficient, 0.70. Three synthetic curves through both points yield three different local damping terms when the full force is linearized.
---

# 两档风速下的阻力系数均为 0.70

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d5bb728c6883/original.json) 中的 `draft.artifact`。

> Fontecha 等（Energies 2022，doi:10.3390/en15061984）表3的 70 mm 凹点圆柱在 7.95 和 13.06 m/s 下均列 C_D=0.70。仅凭这两个点，无法判定阻力系数随相对风速变化对局部准定常阻尼的贡献。保持两点不动，三条合成曲线在低速点给出 0.700、0.817、0.583 的有效阻力系数。该导数项取决于怎样定义增量力，不能直接用来解释表4的分组拟合偏差。

## 依据

- [Along-Wind Aerodynamic Damping of Wind Turbine Towers: Determination by Wind Tunnel Tests and Impact on Tower Lifetime](https://doi.org/10.3390/en15061984)
- [原投稿 #400](https://github.com/Ephemeral6/OpenSciLang/pull/400) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-87e8903aab2a/drag-slope.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
