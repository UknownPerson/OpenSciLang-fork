---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-024633
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/407e42de53b09e6bb9a38eca4f741f238788e140/contributions/ocean-c771fb765472/netcdf-units-sentinel-table4-covariance-audit.json
paper: A climate data record of atmospheric moisture and sea surface temperature from satellite observations | https://doi.org/10.5194/essd-17-4651-2025
kind: 反例
---

# Audit of Fu et al. (2025) CWV & SST CDR: NetCDF 273.15 K Unit & Sentinel-Merge Corruption, Table 4 Sign/Log-Square Errors, Error Covariance & GNSS/Covariance Contradictions

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-16d86ac46e95/original.json) 中的 `draft.artifact`。

> Primary-source forensic audit of Fu et al. (Earth Syst. Sci. Data, 17, 4651–4670, 2025; https://doi.org/10.5194/essd-17-4651-2025, CC BY 4.0 VoR; zero corrigenda in Crossref/Copernicus), cross-checked against its published 1.99 GB Zenodo CDR archive (https://doi.org/10.5281/zenodo.14539414, Mean_CWV_SST_CDR_S200206_E202205_C202412.nc, MD5 5448188e5b8af33104f4eae88d687716), peer-review response (essd-2024-608-AR1), and catalog comparison source Merchant & Embury (Remote Sens. 12, 2554, 2020; https://doi.org/10.3390/rs12162554). Alongside five quantitative passing controls (4/5 Table 4 CWV Jacobians and Eq. 6 CWV = 22.975 mm;

## 依据

- [A climate data record of atmospheric moisture and sea surface temperature from satellite observations](https://doi.org/10.5194/essd-17-4651-2025)
- [原投稿 #765](https://github.com/Ephemeral6/OpenSciLang/pull/765) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/407e42de53b09e6bb9a38eca4f741f238788e140/contributions/ocean-c771fb765472/netcdf-units-sentinel-table4-covariance-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：缺少原始处理代码，不能确定输出差异的成因。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
