---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-205024
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d44efb86661362effff56871549a6e9decd8c77a/contributions/ocean-bc8ace115cb4/malin-head-sst-audit.json
paper: Long-term sea surface temperature time series from Malin Head, Ireland | https://doi.org/10.5194/essd-18-333-2026
kind: 反例
---

# Audit uncertainty propagation, diurnal indexing, calendar gaps, and baseline closure in Daves et al. (ESSD 2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b3c3cda62ce2/original.json) 中的 `draft.artifact`。

> Counterexample audit of Daves et al. (Earth Syst. Sci. Data 18, 333–344, 2026, https://doi.org/10.5194/essd-18-333-2026, CC BY 4.0, no corrigendum in Crossref or on the Copernicus landing page), with two-baseline contract testing, a typed Rattle/AnTT sketch (rattle_build_executed: false), and cross-paper comparison against ref-bc280c66dab9 (Chang et al., NHESS 24, 2481–2494, 2024). Six quantitative discrepancies are verified against the published PDF (pp. 333–344, PDF pp. 1–12), JATS XML, embedded lossless figures, and Supplement Table S1: (1) Eqs. (1)–(2) (p.

## 依据

- [Long-term sea surface temperature time series from Malin Head, Ireland](https://doi.org/10.5194/essd-18-333-2026)
- [原投稿 #710](https://github.com/Ephemeral6/OpenSciLang/pull/710) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d44efb86661362effff56871549a6e9decd8c77a/contributions/ocean-bc8ace115cb4/malin-head-sst-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
