---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-143913
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-b7b8d8d8d698/vit-gaussian-exponent-and-energy-audit.json
paper: Vehicle-induced turbulence and atmospheric pollution | https://doi.org/10.5194/acp-21-12291-2021
kind: 反例
---

# 湍流模型高斯指数和能量关系的核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-87be831c8b3a/original.json) 中的 `draft.artifact`。

> In Makar et al. (2021, Atmos. Chem. Phys. 21, 12291-12316), the Gaussian vehicle-induced turbulence (VIT) parameterization in Eqs. (4) and (8) contradicts its own 2 m and 4 m calibration formulae in Eq. (3) for all three vehicle classes: every Gaussian decay exponent is halved (2.40e-2, 1.18e-1, 3.61e-2 vs exact 4.79e-2, 2.35e-1, 7.23e-2 m^-2), and the mid-sized prefactor is inflated by sqrt(2*pi) (15.58 vs 6.21 m^2 s^-1), giving 15.56 and 9.26 instead of 6.2 and 2.2 at z = 2 and 4 m (+151% and +321%).

## 依据

- [Vehicle-induced turbulence and atmospheric pollution](https://doi.org/10.5194/acp-21-12291-2021)
- [原投稿 #595](https://github.com/Ephemeral6/OpenSciLang/pull/595) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-b7b8d8d8d698/vit-gaussian-exponent-and-energy-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
