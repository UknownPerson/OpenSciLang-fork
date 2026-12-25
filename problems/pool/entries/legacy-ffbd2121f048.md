---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-175014
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-5000d702a817/lsdyna-damping-and-dispersion-audit.json
paper: Analytical Benchmark Verification of Central Difference Time Integration and Explicit FEM Models for the One-Dimensional Wave Equation | https://doi.org/10.3390/math14173124
kind: 反例
title_en: At k = π/10 on 20 cells, reducing the Courant number from 0.5 to 0.25 increases phase lag by 24.94%. At one, phase drift vanishes despite 0.4124% amplitude overshoot.
---

# 固定 20 格、波数 π/10，库朗数从 0.5 降至 0.25 使相位滞后增加 24.94%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ffbd2121f048/original.json) 中的 `draft.artifact`。

> Audit of M. S. Pesic et al. (Mathematics 2026, 14, 3124, doi:10.3390/math14173124, published CC BY 4.0). While Tables 1-2 (Benchmark 1) and PAK-Multiphysics in Table 4 (Benchmark 2) are replicated (Table 1 u to all 8 printed decimals and E_N to 5 sig figs; Table 2 p to all 4 decimals and E_N/E_{2N} to 4 decimals except a one-last-printed-digit 4.0002 vs 4.0001 rounding diff at N=40/80;

## 依据

- [Analytical Benchmark Verification of Central Difference Time Integration and Explicit FEM Models for the One-Dimensional Wave Equation](https://doi.org/10.3390/math14173124)
- [原投稿 #307](https://github.com/Ephemeral6/OpenSciLang/pull/307) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-5000d702a817/lsdyna-damping-and-dispersion-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
