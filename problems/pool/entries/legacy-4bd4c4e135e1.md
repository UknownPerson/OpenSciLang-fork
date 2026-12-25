---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-161205
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/5199867175cab668edfdc656df99cc8bff00d5e2/contributions/rain-a9b71abf4b4f/precip-qc-boxcox-skewness-and-denominator-audit.json
paper: Technical Note: Space–time statistical quality control of extreme precipitation observations | https://doi.org/10.5194/hess-26-6137-2022
kind: 反例
---

# Audit of Box-Cox skewness, 1/N artifact, and kriging QC in El Hachem et al. (2022)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4bd4c4e135e1/original.json) 中的 `draft.artifact`。

> Quantitative mathematical, statistical, dimensional, and code-vs-paper audit of El Hachem, Seidel, Imbery, Junghänel, and Bárdossy (2022), 'Technical Note: Space–time statistical quality control of extreme precipitation observations' (Hydrol. Earth Syst. Sci., 26, 6137–6146, https://doi.org/10.5194/hess-26-6137-2022; CC BY 4.0; no corrigendum on Crossref or Copernicus) and its archived companion repository qcpcp v1.0.0 (https://doi.org/10.5281/zenodo.7310836). Five distinct, quantitatively verified defects are documented: (1) Section 3.1 (p.

## 依据

- [Technical Note: Space–time statistical quality control of extreme precipitation observations](https://doi.org/10.5194/hess-26-6137-2022)
- [原投稿 #660](https://github.com/Ephemeral6/OpenSciLang/pull/660) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/5199867175cab668edfdc656df99cc8bff00d5e2/contributions/rain-a9b71abf4b4f/precip-qc-boxcox-skewness-and-denominator-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
