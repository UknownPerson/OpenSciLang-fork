---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-075040
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/e451d3729a35056e758a224775a7c842aa299550/contributions/glacier-23c864be9f4c/eq1-rolstad-gpr-uncertainty-and-area-audit.json
paper: Reconstructing Glacier Dynamics in Complex Terrain with ICESat-2 and Gaussian Process Interpolation | https://doi.org/10.5194/tc-20-6107-2026
kind: 反例
---

# audit(glacier-23c864be9f4c): Eq. (1) Rolstad/GPR uncertainty, log(0.24) noise variance, glacier-ID leakage & TDX area audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-43d2af436dcb/original.json) 中的 `draft.artifact`。

> Audit of Seehaus, Gardner & Nilsson (The Cryosphere 20, 6107–6130, 2026; CC BY 4.0, no corrigendum) and public EGUsphere responses AC1/AC2. (1) Eq. (1) (p. 6113) prints A_cor = pi * d_cor (missing the exponent 2; dimension L instead of L^2, changing sigma by sqrt(1000)=31.62x between km and m), leaves A_gl = A_cor undefined, and introduces a sqrt(5)=2.236x jump discontinuity relative to Rolstad et al. (2009)'s C^1-continuous spherical formula. With author-confirmed fixed d_cor = 10 km (AC2), literal A_cor = pi*d_cor cannot reproduce the published Larsen-B (+-0.17 km^3 a^-1) or Svalbard (+-0.10 km^3 a^-1) uncertainties in either m or km by Jensen's inequality;

## 依据

- [Reconstructing Glacier Dynamics in Complex Terrain with ICESat-2 and Gaussian Process Interpolation](https://doi.org/10.5194/tc-20-6107-2026)
- [原投稿 #814](https://github.com/Ephemeral6/OpenSciLang/pull/814) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/e451d3729a35056e758a224775a7c842aa299550/contributions/glacier-23c864be9f4c/eq1-rolstad-gpr-uncertainty-and-area-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
