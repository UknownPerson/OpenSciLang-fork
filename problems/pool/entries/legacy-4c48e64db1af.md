---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-232234
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d74dbf6d50ed8526e54b27ccfb155370a57d4064/contributions/exoplanet-273b80c6426e/socrates-photolysis-qy-aliasing-stellar-audit.json
paper: Benchmarking photolysis rates with Socrates (24.11): species for Earth and exoplanets | https://doi.org/10.5194/gmd-19-5305-2026
kind: 反例
---

# Audit of Adams et al. (2026) Socrates 24.11 photolysis: Ly-a QY aliasing (CH4/C2H6), CH3/OCS truncation, Fig. 13 0.02 AU (4x flux) error & Zenodo archive defects

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4c48e64db1af/original.json) 中的 `draft.artifact`。

> Independent quantitative, radiative-transfer, and passive code-vs-data forensic audit of S. M. Adams et al. (Geoscientific Model Development 19, 5305-5341, 2026, doi:10.5194/gmd-19-5305-2026, CC BY 4.0; no corrigendum in Crossref or Copernicus) against its cited Zenodo archive (concept 10.5281/zenodo.15941222 -&gt; version 10.5281/zenodo.18085456, adams_socrates_2512.tar.xz) and upstream Socrates 24.11 (MetOffice/socrates tag um13.7). Passing controls verify Block 2 spectral normalization (1.0000000), Block 3 Rayleigh cutoff at 175 nm, exact actinic-flux and 59/66-pathway sub-band summation closure, Eq.

## 依据

- [Benchmarking photolysis rates with Socrates (24.11): species for Earth and exoplanets](https://doi.org/10.5194/gmd-19-5305-2026)
- [原投稿 #739](https://github.com/Ephemeral6/OpenSciLang/pull/739) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d74dbf6d50ed8526e54b27ccfb155370a57d4064/contributions/exoplanet-273b80c6426e/socrates-photolysis-qy-aliasing-stellar-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
