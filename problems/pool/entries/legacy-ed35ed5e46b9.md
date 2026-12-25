---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-010356
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/f18f8bab5e46284ad72f5b33fcc8348bd2a02e99/contributions/aerosol-12eac4d7aa2a/asi-aod-ssa-aeronet-level2-and-site-swap-audit.json
paper: An AI-based algorithm for retrieving aerosol optical depth and single scattering albedo using All-Sky Imager observations | https://doi.org/10.5194/amt-19-5871-2026
kind: 反例
---

# Audit impossible ARM_SGP AERONET Level 2.0 SSA claim, SGP-mislabeled-as-Beijing Figs. 5 & 7, Fig. 4 vs Table 1 675 nm contradictions, in-sample Fig. 9 duplication, and Chiliński (2019) Eq.

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ed35ed5e46b9/original.json) 中的 `draft.artifact`。

> Primary-source forensic audit of Ni et al. (2026, Atmos. Meas. Tech. 19, 5871–5887, doi:10.5194/amt-19-5871-2026) and comparison paper Chiliński et al. (2019, Atmosphere 10(8), 446, doi:10.3390/atmos10080446) against official NASA AERONET Version 3 archives (ARM_SGP 2024–2025; Beijing_PKU 2017–2021), published Supplement (Fig. S1–S2), EGUsphere author responses (AC1/AC2), and sub-pixel calibrated publisher figures (Figs. 3–12). Eight verified counterexamples refute core validation claims: (1) SGP 'AERONET Version 3 Level 2.0 SSA' is archive-impossible — ARM_SGP has only 31 valid ALM20 and 31 valid HYB20 SSA records in all of 2024 (62 combined;

## 依据

- [An AI-based algorithm for retrieving aerosol optical depth and single scattering albedo using All-Sky Imager observations](https://doi.org/10.5194/amt-19-5871-2026)
- [原投稿 #752](https://github.com/Ephemeral6/OpenSciLang/pull/752) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/f18f8bab5e46284ad72f5b33fcc8348bd2a02e99/contributions/aerosol-12eac4d7aa2a/asi-aod-ssa-aeronet-level2-and-site-swap-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
