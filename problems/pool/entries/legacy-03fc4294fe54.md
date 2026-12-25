---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-211635
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/99d88fc8605efa36266cd780a26bb394667d5191/contributions/photovoltaic-3420dc37af8f/pvrad-uncertainty-lm-integral-tables-audit.json
paper: Irradiance and cloud optical properties from solar photovoltaic systems | https://doi.org/10.5194/amt-16-4975-2023
kind: 反例
---

# Audit Barry et al. (2023) AMT PV irradiance/COD model, PVRAD code, and Zenodo archive

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-03fc4294fe54/original.json) 中的 `draft.artifact`。

> Quantitative audit of Barry et al. (2023, Atmospheric Measurement Techniques 16, 4975-5007; https://doi.org/10.5194/amt-16-4975-2023, CC BY 4.0) together with passive read-only inspection of its archived PVRAD v1.0.0 Python codebase (https://doi.org/10.5281/zenodo.8336425) and Zenodo output archive (https://doi.org/10.5281/zenodo.8335791) finds five verified defects in the version of record (no corrigendum or erratum found): (1) Table 9 (p. 4989) prints 15-min 2018 non-linear GTI rRMSE = 38.1% (RMSE = 172.96 W m^-2), failing half-ULP consistency against Table 8 MBE = 87.55 W m^-2 (18.0%) by &gt;30.4 W m^-2 ([485.01, 487.77] vs.

## 依据

- [Irradiance and cloud optical properties from solar photovoltaic systems](https://doi.org/10.5194/amt-16-4975-2023)
- [原投稿 #718](https://github.com/Ephemeral6/OpenSciLang/pull/718) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/99d88fc8605efa36266cd780a26bb394667d5191/contributions/photovoltaic-3420dc37af8f/pvrad-uncertainty-lm-integral-tables-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：区分截断积分与未截断闭式值。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
