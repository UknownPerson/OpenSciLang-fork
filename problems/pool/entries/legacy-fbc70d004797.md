---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-001432
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/2fc91c5be267e18077732081dd988f0db02f21ff/contributions/sea-93842a747f46/pyciam-seawall-movefactor-datum-audit.json
paper: DSCIM-Coastal v1.1: an open-source modeling platform for global impacts of sea level rise | https://doi.org/10.5194/gmd-16-4331-2023
kind: 反例
---

# Audit of Depsky et al. (2023) DSCIM-Coastal v1.1 & Guaraglia et al. (2026): 1000x seawall land-rent bug, movefactor/GDP errors, lookup/collapse bugs, datum/VLM contract

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-fbc70d004797/original.json) 中的 `draft.artifact`。

> Forensic primary-source audit and modeler contract restoration of Depsky et al. (Geosci. Model Dev. 16, 4331-4366, 2023; DSCIM-Coastal v1.1; zero corrigenda in Crossref/Copernicus) against archived source code pyCIAM v1.1.2 & SLIIDERS v1.1.1 (Zenodo 7693869 & 7693868), upstream Diaz (2016) CIAM.gms, archived Zarr datasets (sliiders-v1.1, suboptimal_capital_by_movefactor, ar5-msl-rel-2005-quantiles, ypk_2000_2100_20221122, diaz2016_inputs_raw), post-publication releases through pyCIAM v1.5.0 (Feb 2026) & SLIIDERS v1.2/PR #18, and comparison study Guaraglia et al. (Front. Water 7:1714041, 2026).

## 依据

- [DSCIM-Coastal v1.1: an open-source modeling platform for global impacts of sea level rise](https://doi.org/10.5194/gmd-16-4331-2023)
- [原投稿 #745](https://github.com/Ephemeral6/OpenSciLang/pull/745) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/2fc91c5be267e18077732081dd988f0db02f21ff/contributions/sea-93842a747f46/pyciam-seawall-movefactor-datum-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
