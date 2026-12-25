---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-154531
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/6a14f584acb2df4c47de9b140dd37b8b12b552e1/contributions/moisture-c659d7ab5b11/kgnlnn-math-tables-code-audit.json
paper: Interpretable soil moisture prediction with a knowledge-guided deep learning approach | https://doi.org/10.5194/hess-30-2973-2026
kind: 反例
---

# Audit KG-NLNN equations, van Genuchten units, tables, and Zenodo code

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ff4312c1844b/original.json) 中的 `draft.artifact`。

> Audit of Y. Wang et al. (Hydrol. Earth Syst. Sci. 30, 2973-2994, 2026, doi:10.5194/hess-30-2973-2026, CC BY 4.0) and read-only inspection of its archived Zenodo repository (doi:10.5281/zenodo.10408929). While Table 1's 20 soil-texture triples sum to 100% and Fig. 10's UpperBethlehem (R^2, RMSE) pairs are mutually consistent (implied sigma_y = 5.108%-5.141%), six concrete quantitative and structural defects undermine the published equations, tables, and fitting-vs-extrapolation claims: (1) Eqs. (8)-(11) & (13) (pp. 2978-2979) double-count column j=0 (overlapping j=0 with i&gt;j and i=j), and Eq. (7)'s outer tanh combined with Eq.

## 依据

- [Interpretable soil moisture prediction with a knowledge-guided deep learning approach](https://doi.org/10.5194/hess-30-2973-2026)
- [原投稿 #655](https://github.com/Ephemeral6/OpenSciLang/pull/655) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/6a14f584acb2df4c47de9b140dd37b8b12b552e1/contributions/moisture-c659d7ab5b11/kgnlnn-math-tables-code-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
