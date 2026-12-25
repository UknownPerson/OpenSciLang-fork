---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-163856
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/58be17298a00fa12c5ba137e44a058f780284cee/contributions/aerosol-43a37f15378d/seviri-multilayer-aod-audit.json
paper: Multi-layer retrieval of aerosol optical depth in the troposphere using SEVIRI data: a case study of the European continent | https://doi.org/10.5194/amt-18-1415-2025
kind: 反例
---

# Counterexamples and quantitative audit of Pashayi et al. (2025) SEVIRI multi-layer AOD

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-1bf9b0b8eb71/original.json) 中的 `draft.artifact`。

> Independent published-PDF and Supplement audit with six quantitative counterexamples for Pashayi, Satari, and Momeni Shahraki (Atmos. Meas. Tech., 18, 1415–1439, 2025, doi:10.5194/amt-18-1415-2025; Supplement doi:10.5194/amt-18-1415-2025-supplement), paired with Léon, Martiny, and Merlet (Remote Sensing, 12(18), 3099, 2020, doi:10.3390/rs12183099). (CE1) Printed Eq. (2) (p. 1421) omits parentheses around (C1 v_c^3 / R_bar + 1), producing -21.59 K to -60.32 K cold biases across all eight Table 1 thermal channels at 290 K under ln (-51.41 K at IR 10.8, -55.57 K at IR 12.0;

## 依据

- [Multi-layer retrieval of aerosol optical depth in the troposphere using SEVIRI data: a case study of the European continent](https://doi.org/10.5194/amt-18-1415-2025)
- [原投稿 #666](https://github.com/Ephemeral6/OpenSciLang/pull/666) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/58be17298a00fa12c5ba137e44a058f780284cee/contributions/aerosol-43a37f15378d/seviri-multilayer-aod-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
