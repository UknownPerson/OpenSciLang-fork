---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-031434
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/4b98c25854950eb9e6541902424c99cface01a74/contributions/ocean-53e7ecb0da3b/dincae-v1-dropout-seasonal-table2-loss-audit.json
paper: DINCAE 1.0: a convolutional neural network with error estimates to reconstruct sea surface temperature satellite observations | https://doi.org/10.5194/gmd-13-1609-2020
kind: 反例
---

# Forensic Audit of DINCAE 1.0 (Barth et al., GMD 2020): Disabled Dropout, Missing 2π Seasonality, Table 2 Depth-Ablation Swap, Output-Layer & Loss/Averaging Contradictions

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-495b0761e3ad/original.json) 中的 `draft.artifact`。

> Primary-source forensic audit of Barth et al. (Geosci. Model Dev., 13, 1609–1622, 2020; https://doi.org/10.5194/gmd-13-1609-2020, CC BY 4.0 VoR; zero corrigenda in Crossref/Copernicus), cross-checked passively (zero untrusted author code executed) against its cited Zenodo v1.0.0 code archive (https://doi.org/10.5281/zenodo.3691745, commit 78cdae8, DINCAE.py), official TensorFlow v1.12.0 core layers source, high-res vector figure PDFs (Figs. 2, 3, 5), the open peer-review trail (gmd-2019-128 preprint, RC4, AC4, AC2, SC1), post-release GitHub commits, and catalog comparison source Lou et al. (Remote Sens. 16, 3216, 2024; https://doi.org/10.3390/rs16173216).

## 依据

- [DINCAE 1.0: a convolutional neural network with error estimates to reconstruct sea surface temperature satellite observations](https://doi.org/10.5194/gmd-13-1609-2020)
- [原投稿 #770](https://github.com/Ephemeral6/OpenSciLang/pull/770) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/4b98c25854950eb9e6541902424c99cface01a74/contributions/ocean-53e7ecb0da3b/dincae-v1-dropout-seasonal-table2-loss-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
