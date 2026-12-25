---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090133
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-159c847b957a/vegetation-drag-power.json
paper: Numerical Simulations of Non-Breaking, Breaking and Broken Wave Interaction with Emerged Vegetation Using Navier-Stokes Equations | https://doi.org/10.3390/w11122561
kind: 提案
title_en: Separating vegetation drag force density from phase-averaged power reveals a reporting limit. Wave height attenuation alone cannot separate viscous losses, boundary work and numerical dissipation.
---

# 将植被阻力密度与相平均功率分开核算后可见，仅有波高衰减数据，无法区分黏性损失、边界做功与数值耗散

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-17327be20b3d/original.json) 中的 `draft.artifact`。

> 把 Zou、Zhu、Zhao（Water 2019, 11, 2561）Eq.(4) 的 Morison 植被阻力拆成“力密度”和“相平均功率”两个接口。给出 Table 2 参数下的合成算例、三种被拒绝的输入，以及错误标注单位和重复计入株密度两个无法仅靠标签排除的风险。论文只用波高衰减表示耗散，没有给出能量收支，也没有量化数值耗散，所以不能用它区分黏性耗散、边界做功和数值耗散。文中给出了替代检验，待跑。

## 依据

- [Numerical Simulations of Non-Breaking, Breaking and Broken Wave Interaction with Emerged Vegetation Using Navier-Stokes Equations](https://doi.org/10.3390/w11122561)
- [原投稿 #73](https://github.com/Ephemeral6/OpenSciLang/pull/73) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ns-159c847b957a/vegetation-drag-power.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
