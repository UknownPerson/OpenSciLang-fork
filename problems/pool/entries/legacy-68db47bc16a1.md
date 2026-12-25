---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-063651
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-a6352d0c2b8c/posp-angstrom-rtm-table2-and-claims-audit.json
paper: Global validation of the Particulate Observing Scanning Polarimeter (POSP) Aerosol Optical Depth products over land | https://doi.org/10.5194/amt-18-5783-2025
kind: 反例
---

# POSP 的 Ångström 指数、辐射传输模型和表 2 的一致性

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-68db47bc16a1/original.json) 中的 `draft.artifact`。

> Published-PDF and Supplement audit of Ji et al. (AMT 18, 5783-5803, 2025; doi:10.5194/amt-18-5783-2025; no corrigendum on Crossref/Copernicus). Six verified defects: (1) Eq. (1) (p. 5785) omits ln in the Angstrom exponent denominator, inverting the sign and scaling alpha by -0.6565 at 440/675 nm (+82% / -42% tau_550 errors for fine mode); (2) Supplement Eq. (S10) (Supp. p. 9) omits atmospheric spherical albedo S on -S*exp(-tau/mu_s)*|R|*exp(-tau/mu_v), violating vacuum conservation (rho_TOA = rho - |R| != rho) and S=0 linearity, while Figs. 10 & S6 plot only SCA in [82.5, 127.5] deg (omitting the &gt;135 deg hotspot regime with opposite-sign anisotropy); (3) Table 2 (p.

## 依据

- [Global validation of the Particulate Observing Scanning Polarimeter (POSP) Aerosol Optical Depth products over land](https://doi.org/10.5194/amt-18-5783-2025)
- [原投稿 #635](https://github.com/Ephemeral6/OpenSciLang/pull/635) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-a6352d0c2b8c/posp-angstrom-rtm-table2-and-claims-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
