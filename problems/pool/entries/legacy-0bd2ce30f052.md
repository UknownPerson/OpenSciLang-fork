---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-020621
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1d982868581606937c952b5a6aaf45840348a0ae/contributions/glacier-7d759dd5fb62/cosipy-pymc-double-counting-albedo-bug-ks-and-seb-audit.json
paper: Towards the Bayesian calibration of a glacier surface energy balance model for unmonitored glaciers | https://doi.org/10.5194/tc-20-7397-2026
kind: 反例
---

# Audit of Richter et al. (2026) TC Bayesian COSIPY: PyMC observed= double-counting & Stage-1 SLA leakage, standardized KS test, albedo.py global 0.30 bug, 10x pf prior & LHS2/SEB audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-0bd2ce30f052/original.json) 中的 `draft.artifact`。

> Primary-source forensic audit of J. N. Richter et al. (The Cryosphere 20, 7397-7429, 2026, doi:10.5194/tc-20-7397-2026; Supplement; Zenodo code/data archive 10.5281/zenodo.21810196 v1.1.0; CC BY 4.0; no published corrigendum), with cross-paper SEB contract comparison against Giese et al. (The Cryosphere 14, 1555-1572, 2020, doi:10.5194/tc-14-1555-2020). Passing controls verify Table 2 annual mass balance means (-1.714, -1.228, -1.374), Pearson r (0.93, 0.87), MAE (0.50, 0.38), and mean 95% CI width (0.314 m w.e. a^-1) within half-ULP; VoR PDF Eqs.

## 依据

- [Towards the Bayesian calibration of a glacier surface energy balance model for unmonitored glaciers](https://doi.org/10.5194/tc-20-7397-2026)
- [原投稿 #764](https://github.com/Ephemeral6/OpenSciLang/pull/764) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1d982868581606937c952b5a6aaf45840348a0ae/contributions/glacier-7d759dd5fb62/cosipy-pymc-double-counting-albedo-bug-ks-and-seb-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
