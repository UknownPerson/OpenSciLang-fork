---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-115830
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boltzmann-8a467280f4f6/lbfs-interface-moment-contract.json
paper: From Lattice Boltzmann Method to Lattice Boltzmann Flux Solver | https://doi.org/10.3390/e17117713
kind: 提案
title_en: The D2Q9 collision and interface examples preserve zeroth and first moments. In equation (5), diagonal D2Q4 velocities give 2uT, while axial velocities recover uT.
---

# D2Q9 碰撞和界面重构算例均保持零阶与一阶矩

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f23ee50676c1/original.json) 中的 `draft.artifact`。

> Wang、Yang、Shu (2015) 的 D2Q9 碰撞及 LBFS 界面重构在有理数算例中保持零阶和一阶矩。界面归侧会改变二阶矩。按式 (5) 直读对角 D2Q4 得 2uT，轴向速度才给 uT。界面算例的公分母需 68 位，改用有界 i128 编码草案，未编译或机证。

## 依据

- [From Lattice Boltzmann Method to Lattice Boltzmann Flux Solver](https://doi.org/10.3390/e17117713)
- [原投稿 #132](https://github.com/Ephemeral6/OpenSciLang/pull/132) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boltzmann-8a467280f4f6/lbfs-interface-moment-contract.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
