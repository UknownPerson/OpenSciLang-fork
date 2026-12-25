---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-031445
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1fc2d2ebe33c04422c43672b351a3df6be1ba273/contributions/evap-562b8b2e8b8d/evaspa-bessel-site-leak-floor-and-et-contract-audit.json
paper: Uncertainties in long-term ensemble estimates of contextual evapotranspiration over southern France | https://doi.org/10.5194/hess-30-1117-2026
kind: 反例
---

# Asymmetric Bessel SD rank flips in Fig. 10, undisclosed 22.2% G6/G7 dropout & 12-vs-8 site leak, floor()/Forest-Bias contradictions, code/Eq. bugs, and ET_a-vs-ET_0 cross-paper audit of Mwangi et al.

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9fa900cf1c39/original.json) 中的 `draft.artifact`。

> Primary-source forensic audit of Mwangi et al. (2026, HESS 30, 1117–1142, https://doi.org/10.5194/hess-30-1117-2026) and its cited GitHub analysis code (sambugu/et@6ca14c8, ET_ext.m), paired with cross-paper contract analysis against Nauman et al. (2023, Sensors 23, 7583, https://doi.org/10.3390/s23177583). We establish six quantitative counterexample groups: (CE1) ET_ext.m uses Bessel-corrected sample SD (n-1) rather than published Eq.

## 依据

- [Uncertainties in long-term ensemble estimates of contextual evapotranspiration over southern France](https://doi.org/10.5194/hess-30-1117-2026)
- [原投稿 #771](https://github.com/Ephemeral6/OpenSciLang/pull/771) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1fc2d2ebe33c04422c43672b351a3df6be1ba273/contributions/evap-562b8b2e8b8d/evaspa-bessel-site-leak-floor-and-et-contract-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
