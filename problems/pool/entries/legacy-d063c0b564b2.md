---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-121045
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boltzmann-0c6f46f20ccd/vlbm-collision-moment-contract.json
paper: Lattice Boltzmann Methods for compressible magnetohydrodynamics | https://doi.org/10.1093/mnras/stag1979
kind: 提案
title_en: When BGK equilibrium uses current component densities and the specified target flux, collision gives that flux exactly if and only if τ = 1 or the incoming flux already matches.
---

# 用各分量当前零阶矩和目标通量构造平衡态时，纯 BGK 碰撞后通量达标的充要条件是 τ = 1 或碰撞前已达标

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d063c0b564b2/original.json) 中的 `draft.artifact`。

> 核对 Bukreev 等 (MNRAS 553, 2026) 的向量格子玻尔兹曼模型。若平衡态用各分量的当前零阶矩和给定目标通量构造，纯 BGK 碰撞守恒各分量零阶矩，一阶矩相对目标的偏差乘以 1−1/τ。碰撞后通量匹配的充要条件是 τ=1 或碰撞前一阶矩已匹配，无需分布完全平衡。均质化目标、静态边界赋值和非零源项可能改变局部零阶矩。周期迁移保持全局零阶和一阶矩。给出精确有理数算例与未构建的 Rattle/AnTT 合同草案。

## 依据

- [Lattice Boltzmann Methods for compressible magnetohydrodynamics](https://doi.org/10.1093/mnras/stag1979)
- [原投稿 #145](https://github.com/Ephemeral6/OpenSciLang/pull/145) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/boltzmann-0c6f46f20ccd/vlbm-collision-moment-contract.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
