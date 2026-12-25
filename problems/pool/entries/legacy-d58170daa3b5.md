---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-161252
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/stellar-64f631979ef1/surface-composition-interface.json
paper: Coupling 1D stellar evolution with 3D-hydrodynamical simulations on-the-fly – III: stellar evolution at different metallicities | https://doi.org/10.1093/mnras/staf937
kind: 提案
title_en: Recomputing two stellar luminosities with the Stefan–Boltzmann law gives differences of −0.01% and +0.53%. Simple rounding cannot explain the latter.
---

# 用斯特藩–玻尔兹曼定律复算两个恒星模型的光度，偏差分别为 −0.01% 和 +0.53%，后者超出简单舍入范围

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d58170daa3b5/original.json) 中的 `draft.artifact`。

> 核对 Zhou 等（MNRAS 540, 3400, 2025；依据 arXiv:2506.05094v1）的 1D–3D 耦合。A 按 §3.2 闭合初始成分 Y=0.248+0.97Z、X+Y+Z=1。B 用匹配点当前 X、Z 和 log g 预选插值分支，不能保证实际网格覆盖。论文的 [Fe/H] 范围不能直接当作 [M/H] 范围，草案仅用自设的 [M/H] 窗口作筛查。初始成分须经演化或独立表面数据过渡，太阳初始与表面 Z/X 的对数相差约 0.046 dex。AI Phe 两星模型年龄差约 0.85%，用表中 M、R 估计的 log g 分别为 3.598 和 4.003。用斯特藩–玻尔兹曼公式复算表 3、表 4 最佳模型 L，偏差 −0.01% 和 +0.53%，后者超出简单印刷舍入范围。Rattle 草案未构建、未证明。

## 依据

- [Coupling 1D stellar evolution with 3D-hydrodynamical simulations on-the-fly – III: stellar evolution at different metallicities](https://doi.org/10.1093/mnras/staf937)
- [原投稿 #278](https://github.com/Ephemeral6/OpenSciLang/pull/278) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/stellar-64f631979ef1/surface-composition-interface.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
