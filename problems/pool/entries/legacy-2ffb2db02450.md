---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-163838
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/5dd58170b72d6ecbe540cbe17eec4ab06194dfb7/contributions/rain-d15fd52f9f8e/euro-cordex-downscaling-math-audit.json
paper: Probabilistic downscaling of EURO-CORDEX precipitation data for the assessment of future areal precipitation extremes for hourly to daily durations | https://doi.org/10.5194/hess-29-1335-2025
kind: 反例
---

# Quantitative mathematical audit of El Hachem et al. (HESS 2025)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2ffb2db02450/original.json) 中的 `draft.artifact`。

> Quantitative mathematical and statistical audit of A. El Hachem, J. Seidel & A. Bárdossy (Hydrol. Earth Syst. Sci., 29, 1335–1357, 2025; DOI: 10.5194/hess-29-1335-2025; published CC BY 4.0; no corrigendum on Crossref or Copernicus) identifies five concrete mathematical, linear-algebraic, dimensional, and table/figure defects in the published spatial-recorrelation, tail-extrapolation, and variogram-rescaling pipeline, plus secondary formula/unit/table mismatches: (1) Eq. (4) (p. 1341) swaps Gaussian correlation rho_g(u,v) and indicator correlation rho_i(u,v) in the bivariate Gaussian Sheppard/tetrachoric integral, mapping rho_i -&gt;

## 依据

- [Probabilistic downscaling of EURO-CORDEX precipitation data for the assessment of future areal precipitation extremes for hourly to daily durations](https://doi.org/10.5194/hess-29-1335-2025)
- [原投稿 #665](https://github.com/Ephemeral6/OpenSciLang/pull/665) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/5dd58170b72d6ecbe540cbe17eec4ab06194dfb7/contributions/rain-d15fd52f9f8e/euro-cordex-downscaling-math-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
