---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-062217
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/39987b1eed6e5e977a116835380ddf86c580bd18/contributions/aerosol-3aaa62a58798/cams-eac4-aod-equations-zenodo-and-oni-audit.json
paper: Two decades of aerosol optical depth evolution from CAMS reanalysis | https://doi.org/10.5194/acp-26-18027-2026
kind: 反例
---

# Moustaka et al. (2026) CAMS EAC4 AOD equations, Zenodo archive, Table S1 & ONI

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-3e2aa686fd8d/original.json) 中的 `draft.artifact`。

> Independent published-PDF, Supplement, and Zenodo-dataset audit with minimal model and counterexamples for Moustaka et al. (Atmos. Chem. Phys., 26, 18027–18066, 2026, doi:10.5194/acp-26-18027-2026; Supplement doi:10.5194/acp-26-18027-2026-supplement; Zenodo doi:10.5281/zenodo.18783933). (CE1) Printed Pearson correlation Eq. (3) (p. 18032) inserts a spurious leading minus sign and terminates the denominator square root before sum(M_i - M_bar)^2, inverting sign, breaking [-1, 1] and scale invariance (e.g. O=M=[0.10,0.30] yields R=-7.0711 instead of +1; global EAC4 N=1,657,564, SD_M=0.202 shrinks +0.84 to -0.00323, 260.1x), whereas Fig.

## 依据

- [Two decades of aerosol optical depth evolution from CAMS reanalysis](https://doi.org/10.5194/acp-26-18027-2026)
- [原投稿 #802](https://github.com/Ephemeral6/OpenSciLang/pull/802) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/39987b1eed6e5e977a116835380ddf86c580bd18/contributions/aerosol-3aaa62a58798/cams-eac4-aod-equations-zenodo-and-oni-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
