---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-062231
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/203cb6fcf3760772ec50b096aae49168fb780786/contributions/shallow-deb5b62c1969/parma-nse-rmse-ci-and-speedup-audit.json
paper: Discharge hydrograph estimation at upstream-ungauged sections by coupling a Bayesian methodology and a 2-D GPU shallow water model | https://doi.org/10.5194/hess-22-5299-2018
kind: 反例
---

# Parma Table 2 half-ULP Eh-RMSE failure, +/-2 sigma^2 CI error, and Secchia speedup inconsistencies

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c00dd67f6249/original.json) 中的 `draft.artifact`。

> Quantitative audit of Ferrari et al. (2018, Hydrol. Earth Syst. Sci. 22, 5299-5316; https://doi.org/10.5194/hess-22-5299-2018, CC BY 4.0; no corrigendum or erratum found) identifies five internal quantitative, dimensional, and text-vs-table contradictions and evaluates the shallow-water track probe: (1) Both Parma River Table 2 rows (p. 5309) violate the exact Nash-Sutcliffe/RMSE identity Eh = (1 - RMSE^2 / Var_pop(Q_ref)) * 100 (Eqs. 18-19, 21-22;

## 依据

- [Discharge hydrograph estimation at upstream-ungauged sections by coupling a Bayesian methodology and a 2-D GPU shallow water model](https://doi.org/10.5194/hess-22-5299-2018)
- [原投稿 #803](https://github.com/Ephemeral6/OpenSciLang/pull/803) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/203cb6fcf3760772ec50b096aae49168fb780786/contributions/shallow-deb5b62c1969/parma-nse-rmse-ci-and-speedup-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
