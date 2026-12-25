---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-183747
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/perovskite-7109734d66f0/continuity-pce-doping-and-units-audit.json
paper: Numerical Simulation of 30% Efficient Lead-Free Perovskite CsSnGeI3-Based Solar Cells | https://doi.org/10.3390/ma15093229
kind: 反例
title_en: At 100 mW/cm², neither printed current density yields 30.98% efficiency with the reported voltage and fill factor, even allowing for rounding. The comparison paper passes both checks.
---

# 按 100 mW/cm² 辐照度和所报电压、填充因子，两种电流密度即使计入舍入也算不出 30.98% 效率

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cb9962fcd82e/original.json) 中的 `draft.artifact`。

> Audit of Sabbah (Materials 2022, 15, 3229) against Ali et al. (Crystals 2025, 15, 171). Under the usual field convention the printed hole drift term leaves residual +8 for a normalized zero-flux test. At 100 mW/cm² the reported optimal values 1.22 V, 28.18 or 28.19 mA/cm² and 89.52% cannot yield 30.98% under simultaneous nearest rounding. Minimum gaps are approximately 0.0650 and 0.0541 percentage points. Table 1 and §3.2 give absorber doping values a factor 100 apart. Table 3 capture cross-section units yield cm⁴·s in Eq. (5). Degeneracy, lifetime asymmetry and cross-paper parameter substitutions are conditional sensitivity tests.

## 依据

- [Numerical Simulation of 30% Efficient Lead-Free Perovskite CsSnGeI3-Based Solar Cells](https://doi.org/10.3390/ma15093229)
- [原投稿 #333](https://github.com/Ephemeral6/OpenSciLang/pull/333) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/perovskite-7109734d66f0/continuity-pce-doping-and-units-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
