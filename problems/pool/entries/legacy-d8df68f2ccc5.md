---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-151725
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-06e8388646d6/caelis-aod-pwv-and-matrix-audit.json
paper: Daytime and nighttime aerosol optical depth implementation in CÆLIS | https://doi.org/10.5194/gi-9-417-2020
kind: 反例
---

# CAELIS 气溶胶光学厚度、水汽含量和矩阵运算的核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d8df68f2ccc5/original.json) 中的 `draft.artifact`。

> Independent published-PDF audit and counterexamples for González et al. (Geosci. Instrum. Method. Data Syst., 9, 417–433, 2020, doi:10.5194/gi-9-417-2020) paired with Ahn et al. (Sensors, 24(5), 1490, 2024, doi:10.3390/s24051490). (CE1) Printed daytime Eq. (4) (p. 423) places the leading minus sign outside the bracket -[ln(V/(V0 R^-2)) - tau_R m_R - tau_g m_g]/m_a, adding Rayleigh and gas optical depths instead of subtracting them and biasing tau_a by +2(tau_R m_R + tau_g m_g)/m_a (+1.40 at 340 nm where tau_R=0.70, 140x WMO U95 at m=2; +0.0292 at 1640 nm), whereas lunar Eq. (7) (p. 425) keeps the correct subtraction signs as an internal passing control.

## 依据

- [Daytime and nighttime aerosol optical depth implementation in CÆLIS](https://doi.org/10.5194/gi-9-417-2020)
- [原投稿 #607](https://github.com/Ephemeral6/OpenSciLang/pull/607) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-06e8388646d6/caelis-aod-pwv-and-matrix-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
