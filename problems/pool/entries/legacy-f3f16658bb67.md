---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-012624
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-9c1c38bf4841/sphere-extrapolated-radius.json
paper: A solution for the neutron diffusion equation in the spherical and hemispherical reactors using the residual power series | https://doi.org/10.3389/fphy.2023.1229142
kind: 反例
---

# 球形扩散模型的外推边界与表 5 的数值核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f3f16658bb67/original.json) 中的 `draft.artifact`。

> El-Ajou et al. (2023) Table 5 gives 6.9138 cm for the Pu-239 sphere under the extrapolated boundary, flux zero at a_c + 2D. Their own D and B make that rule give π/B − 2D = 6.7439 cm. The same rule reproduces their hemisphere entry, 12.5674 − 2D = 10.5249, and their ZFBC and RBC sphere radii reproduce. The %Error column is relative to RBC diffusion. Against the 6.082547 cm transport radius for the same cross sections (Sood et al.), RBC is +6.9% and is still closest.

## 依据

- [A solution for the neutron diffusion equation in the spherical and hemispherical reactors using the residual power series](https://doi.org/10.3389/fphy.2023.1229142)
- [原投稿 #619](https://github.com/Ephemeral6/OpenSciLang/pull/619) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/diffusion-9c1c38bf4841/sphere-extrapolated-radius.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
