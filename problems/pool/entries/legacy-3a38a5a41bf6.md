---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-234828
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d2433e48ae1caa4c32ddd8eb77f713d34d56c7dd/contributions/sea-9b51ab679cd7/hcc-mdt-rescale-validation-vlm-audit.json
paper: Reconstruction of hourly coastal water levels and counterfactuals without sea level rise for impact attribution | https://doi.org/10.5194/essd-16-1121-2024
kind: 反例
---

# Audit of Treu et al. (2024) HCC & Watson (2022): 1000x MDT bug, unfixed rescale(data), validation/selection-bias errors, VLM confounding

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-3a38a5a41bf6/original.json) 中的 `draft.artifact`。

> Forensic primary-source audit of Treu et al. (ESSD 16, 1121-1136, 2024; HCC dataset; zero corrigenda in Crossref/Copernicus) against archived source code v1.2 (Zenodo 10359838) & v1.3 (Zenodo 15341523), validation archives & notebook (Zenodo 10354898 & 14917518), ISIMIP3a records (ISIMIP.749905 / .1 & Issue #55), and comparison study Watson (Atmosphere 13(1):95, 2022; Sydney Fort Denison). Passing controls reproduce 24/24 Table 1 PSMSL & extreme-surge median/SD cells, Wilcoxon p=5.363e-10, 2015-12 rel-vs-geo alignment (&lt;=0.90 mm), and time-series cfact offset cancellation.

## 依据

- [Reconstruction of hourly coastal water levels and counterfactuals without sea level rise for impact attribution](https://doi.org/10.5194/essd-16-1121-2024)
- [原投稿 #740](https://github.com/Ephemeral6/OpenSciLang/pull/740) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d2433e48ae1caa4c32ddd8eb77f713d34d56c7dd/contributions/sea-9b51ab679cd7/hcc-mdt-rescale-validation-vlm-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
