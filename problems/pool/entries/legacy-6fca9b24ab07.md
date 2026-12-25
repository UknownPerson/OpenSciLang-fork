---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-063709
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ocean-6602a725e289/bulk-flux-table-clim-audit.json
paper: Response of the sea surface temperature to heatwaves during the France 2022 meteorological summer | https://doi.org/10.5194/os-19-629-2023
kind: 反例
---

# 海气通量表与气候平均值的核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-6fca9b24ab07/original.json) 中的 `draft.artifact`。

> Quantitative audit and counterexamples for Guinaldo et al. (2023, Ocean Sci. 19, 629-647; DOI 10.5194/os-19-629-2023; Zenodo 10.5281/zenodo.7194099) identifying five distinct, reproducible mathematical, physical, statistical, and code-level defects: (1) Eqs. (3)-(4) (p. 632) reuse seawater density rho_0 (~1025 kg m^-3) instead of air density rho_a (~1.20 kg m^-3, ~854x error), pair L_v with Delta q in g kg^-1 (1000x unit mismatch), and prescribe boiling-point L_v = 2.26 MJ kg^-1 (-7.2% to -8.1% below COARE 3.0 values at 17.6-28.3 C; combined literal Eq. 4 error ~7.91e5x at 26.1 C);

## 依据

- [Response of the sea surface temperature to heatwaves during the France 2022 meteorological summer](https://doi.org/10.5194/os-19-629-2023)
- [原投稿 #636](https://github.com/Ephemeral6/OpenSciLang/pull/636) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ocean-6602a725e289/bulk-flux-table-clim-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
