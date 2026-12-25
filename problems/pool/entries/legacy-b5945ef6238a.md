---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-214411
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-5081c4410865/dielectric-loss.json
paper: Soil dielectric characterization during freeze–thaw transitions using L-band coaxial and soil moisture probes | https://doi.org/10.5194/hess-25-1117-2021
kind: 提案
title_en: In a smooth-interface model, ignoring dielectric loss reverses the reflectance ranking for thawed clay loam. Changing just one real component from 21.7 to 20.0 removes the reversal.
---

# 在光滑界面模型下，把介电损耗设为零会颠倒融态黏壤土两组输入的反射率排序

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b5945ef6238a/original.json) 中的 `draft.artifact`。

> 融态黏壤土的介电损耗能改变正入射反射率的预测排序。分别用 Mavrovic 等（2021）表 2 中 L 波段同轴探针与 50 MHz HydraProbe 各自探测体积的复介电中心值，光滑半空间模型给出 HP 减同轴探针的功率反射率差 +0.00949。两者损耗都设零，差变为 −0.00928。只把 HP 实部从 21.7 改为表列 21.7±2.0 内的 20.0，含损耗时差也变负。排序依赖输入，不能据此判定同频仪器偏差或卫星亮温误差。

## 依据

- [Soil dielectric characterization during freeze–thaw transitions using L-band coaxial and soil moisture probes](https://doi.org/10.5194/hess-25-1117-2021)
- [原投稿 #402](https://github.com/Ephemeral6/OpenSciLang/pull/402) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/moisture-5081c4410865/dielectric-loss.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
