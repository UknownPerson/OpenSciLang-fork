---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-234849
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/347d171dc4524010b37997b2483c9524a5fc1cd3/contributions/aerosol-d8152e1142ec/holvol-v1-vssi-transfer-shares-and-netcdf-audit.json
paper: Volcanic stratospheric sulfur injections and aerosol optical depth during the Holocene (past 11 500 years) from a bipolar ice-core array | https://doi.org/10.5194/essd-14-3167-2022
kind: 反例
---

# Audit 43% vs +75.4% transfer error, Fig. 8/Abstract/Sect. 3.1 contradictions, Fig. S7a 2x rate bug, NetCDF sigma/lat corruptions, Table 3 math, and Fig. S10 p&lt;0.01 failure in Sigl et al. (2022)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ba7383bcc6be/original.json) 中的 `draft.artifact`。

> Independent primary-source forensic audit, minimal Eq. (1)/EVA 550 nm model, and eight verified counterexamples for Sigl, Toohey, McConnell, Cole-Dai, and Severi (Earth Syst. Sci. Data, 14, 3167–3195, 2022, doi:10.5194/essd-14-3167-2022), its Copernicus Supplement (doi:10.5194/essd-14-3167-2022-supplement), and archived PANGAEA HolVol v1.0 VSSI dataset (doi:10.1594/PANGAEA.928646; HolVol_volcanic_stratospheric_sulfur_injection_v1.0.nc, N=1,384 rows, created 9 June 2020), traced back to Toohey & Sigl (2017, ESSD 9, 809–831, eVolv2k) and Toohey et al. (2016, GMD 9, 4049–4070, EVA v1.2). No corrigenda or errata exist in Crossref or Copernicus.

## 依据

- [Volcanic stratospheric sulfur injections and aerosol optical depth during the Holocene (past 11 500 years) from a bipolar ice-core array](https://doi.org/10.5194/essd-14-3167-2022)
- [原投稿 #742](https://github.com/Ephemeral6/OpenSciLang/pull/742) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/347d171dc4524010b37997b2483c9524a5fc1cd3/contributions/aerosol-d8152e1142ec/holvol-v1-vssi-transfer-shares-and-netcdf-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
