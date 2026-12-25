---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-051149
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/26c337efaf594f9427c75fe82010b39af680a853/contributions/porous-cfc9d73bb55e/semi-continuum-units-hysteresis-table2-audit.json
paper: Semi-continuum modeling of unsaturated porous media flow to explain Bauters' paradox | https://doi.org/10.5194/hess-27-1279-2023
kind: 反例
---

# units, K_PS detachment, Table 2 pooling, and code bugs in Kmec et al. (2023)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-033313c2ccbe/original.json) 中的 `draft.artifact`。

> Quantitative and archived-code/data audit of Kmec et al. (2023, Hydrol. Earth Syst. Sci. 27, 1279-1300; https://doi.org/10.5194/hess-27-1279-2023, CC BY 4.0; no corrigendum/erratum found) uncovers five verified contradictions across the published paper, archived MATLAB code (10.5281/zenodo.6837742), and archived simulation outputs (10.5281/zenodo.7657002): (1) Published Eqs. (5a)-(5b) (p. 1282) omit the hydrostatic conversion factor rho*g/100 = 98.1 Pa cm^-1 (yielding cm water head -5.8806 and -13.7258 cm at S=0.5 vs Fig. 1 / vanGenuchten.m line 22 Pa values -576.89 and -1346.50 Pa, a 98.1x cm / 9,810x SI error), and Eq.

## 依据

- [Semi-continuum modeling of unsaturated porous media flow to explain Bauters' paradox](https://doi.org/10.5194/hess-27-1279-2023)
- [原投稿 #793](https://github.com/Ephemeral6/OpenSciLang/pull/793) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/26c337efaf594f9427c75fe82010b39af680a853/contributions/porous-cfc9d73bb55e/semi-continuum-units-hysteresis-table2-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：仅凭边界条件不同，不能推断研究者有意隐瞒。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
