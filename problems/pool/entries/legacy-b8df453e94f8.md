---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-120110
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-554fe6d6a90b/plane-stress-invariant.json
paper: Structural Testing by Torsion of Scalable Wind Turbine Blades | https://doi.org/10.3390/polym14193937
kind: 提案
title_en: Direct substitution for blade torsion gives 131.15 MPa. Reconstructing principal stresses gives 105.83 MPa if both inputs share one strain rosette reading. Raw channels are unavailable.
---

# 叶片扭转算例直接代入得 131.15 MPa

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b8df453e94f8/original.json) 中的 `draft.artifact`。

> 复核叶片扭转载荷下的平面应力。论文式 (1)–(3) 中 σmax、τmax 分别为最大主应力、平面内最大剪应力。式 (5) 直接代数重算得约 131.15 MPa，若两数来自同一应变花同次观测，按主值还原得约 105.83 MPa。缺原始通道，不能据此确定真实应力。

## 依据

- [Structural Testing by Torsion of Scalable Wind Turbine Blades](https://doi.org/10.3390/polym14193937)
- [原投稿 #140](https://github.com/Ephemeral6/OpenSciLang/pull/140) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-554fe6d6a90b/plane-stress-invariant.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
