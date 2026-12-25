---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-193159
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/c7d0dc7305649ce3bc54fb59d5b4a1c6191fbefc/contributions/evap-2ebc2594e9ca/pm-units-tch-csh-and-partition-audit.json
paper: A novel classifier-guided ensemble framework for global terrestrial evapotranspiration estimates | https://doi.org/10.5194/hess-30-3283-2026
kind: 反例
---

# Primary-source audit: Eq. (1) 1000x unit mismatch, TCH unbounded objective, phantom CSH/R²-vs-r, and Fig. 3 vs Fig. 11 partition impossibility

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f151787dece9/original.json) 中的 `draft.artifact`。

> Primary-source modeler audit (kind=counterexample; AI-assisted; static uncompiled Rattle/AnTT sketch with rattle_build_executed: false) of Ni, Wang, Fu, and Cao (Hydrol. Earth Syst. Sci., 30, 3283–3312, 2026; https://doi.org/10.5194/hess-30-3283-2026; CC BY 4.0 VoR, no corrigendum) establishes four quantitative mathematical, dimensional, and cross-table/figure contradictions plus passing controls: (1) Penman–Monteith Eq. (1) (Sect. 2.2, p. 3285) defines Δ and γ in kPa °C⁻¹ alongside VPD in Pa (1000× unit mismatch; while Eq. (14), p.

## 依据

- [A novel classifier-guided ensemble framework for global terrestrial evapotranspiration estimates](https://doi.org/10.5194/hess-30-3283-2026)
- [原投稿 #696](https://github.com/Ephemeral6/OpenSciLang/pull/696) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/c7d0dc7305649ce3bc54fb59d5b4a1c6191fbefc/contributions/evap-2ebc2594e9ca/pm-units-tch-csh-and-partition-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
