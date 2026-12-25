---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-232213
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1ac097f6d040e7dc6a821b1bfbe90f6d669b23bc/contributions/cloud-9f6281fbe5f3/seviri-dcc-cre-bias-hatching-and-code-audit.json
paper: A Lagrangian perspective on the lifecycle and cloud radiative effect of deep convective clouds over Africa | https://doi.org/10.5194/acp-24-5165-2024
kind: 反例
---

# Audit Fig. 10 -3.74 W m^-2 bias flip, Fig. 5b h_data[0] broadcast bug, Fig. 3 swapped axes, Fig. 8 5-core leak, Fig. S4 16.9x error bars, and 60x cooling-rate error in Jones et al. (2024)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4b52474ee4a5/original.json) 中的 `draft.artifact`。

> Independent primary-source forensic audit, citation trace, and code/vector counterexamples for Jones, Stengel, and Stier (Atmos. Chem. Phys., 24, 5165–5180, 2024, doi:10.5194/acp-24-5165-2024), its Copernicus Supplement (doi:10.5194/acp-24-5165-2024-supplement), and its MD5-verified Zenodo archives — analysis/figure repository (doi:10.5281/zenodo.10834939) and tobac-flow v1.7.6 source (doi:10.5281/zenodo.8317062) — traced back to Jones et al. (2023, AMT 16, 1043–1059), Loeb et al. (2018), and Futyan & Del Genio (2007). No corrigenda or errata exist in Crossref or Copernicus.

## 依据

- [A Lagrangian perspective on the lifecycle and cloud radiative effect of deep convective clouds over Africa](https://doi.org/10.5194/acp-24-5165-2024)
- [原投稿 #737](https://github.com/Ephemeral6/OpenSciLang/pull/737) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1ac097f6d040e7dc6a821b1bfbe90f6d669b23bc/contributions/cloud-9f6281fbe5f3/seviri-dcc-cre-bias-hatching-and-code-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
