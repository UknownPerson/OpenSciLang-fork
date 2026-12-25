---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-024728
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1b5eb6a42f2b06f14558614fdd65d9bf57aa0d31/contributions/porous-80075a332c9c/li-2026-porous-eddy-solute-transport-audit.json
paper: Eddy-driven effects on solute transport in porous media | https://doi.org/10.5194/hess-30-2557-2026
kind: 反例
---

# Audit Li et al. (2026, HESS 30): SH/FCC crystal mislabeling & Kepler reversal, fixed-porosity confounding, Eq. (8) missing theta_m (2.47x), 11x-69x Table 2 split, 163x-252x Fig.

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-dfe8746052bd/original.json) 中的 `draft.artifact`。

> Forensic audit of Z. Li et al. (2026, Hydrol. Earth Syst. Sci. 30, 2557-2577, doi:10.5194/hess-30-2557-2026, CC BY 4.0) and cross-paper comparison with B. Fayziev et al. (2025, Applied Mechanics 6(4), 89, doi:10.3390/applmech6040089; archived GitHub/Zenodo record 17678686, inspected passively). Primary paper counterexamples: (1) Crystal-packing mislabeling & Kepler reversal (Sect. 2.1 p. 2558, Fig. 14 p. 2570): claims tightness increases SC -&gt; FCC -&gt; BCC with porosities 0.476, 0.398, 0.266 and mechanically equilibrated RP porosity 0.645, whereas Kepler's theorem guarantees phi_FCC = 1 - pi*sqrt(2)/6 = 0.25952 &lt;

## 依据

- [Eddy-driven effects on solute transport in porous media](https://doi.org/10.5194/hess-30-2557-2026)
- [原投稿 #768](https://github.com/Ephemeral6/OpenSciLang/pull/768) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1b5eb6a42f2b06f14558614fdd65d9bf57aa0d31/contributions/porous-80075a332c9c/li-2026-porous-eddy-solute-transport-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
