---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-070932
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-a15762390f7b/glate-equations-and-stencil-audit.json
paper: Glacier thickness estimations of alpine glaciers using data and modeling constraints | https://doi.org/10.5194/tc-13-2189-2019
kind: 反例
---

# 核对 GlaTE 方程及其离散格式

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a4345350f1ed/original.json) 中的 `draft.artifact`。

> Quantitative audit of Langhammer et al. (2019, The Cryosphere 13, 2189–2202, doi:10.5194/tc-13-2189-2019) and its June 29, 2019 MATLAB release (gitlab.com/hmaurer/glate, commit ab632a60) reveals six concrete mathematical, dimensional, conservation-law, operator, and data/code defects: (1) Eq. (5) omits parentheses around (rho*g*sin(phi))^2, breaking dimensional homogeneity (Pa^(4/5) m^(1/5) vs Pa) and underestimating basal shear stress and uncalibrated ice thickness by (rho*g)^(1/5) = 6.168x (-83.79%); (2) Eq.

## 依据

- [Glacier thickness estimations of alpine glaciers using data and modeling constraints](https://doi.org/10.5194/tc-13-2189-2019)
- [原投稿 #642](https://github.com/Ephemeral6/OpenSciLang/pull/642) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-a15762390f7b/glate-equations-and-stencil-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
