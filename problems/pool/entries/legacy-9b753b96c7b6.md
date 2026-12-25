---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-173622
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/7e1d2fc11ba5cedb9605bf5c2d45b37fb0568e63/contributions/aerosol-26608502a2d9/no2-aod-ae-quantiles-audit.json
paper: Assessment of the impact of NO 2 contribution on aerosol-optical-depth measurements at several sites worldwide | https://doi.org/10.5194/amt-17-5525-2024
kind: 反例
---

# Audit of Eq. (8), quantile/order-statistic impossibilities, and AE/trend contradictions in Masoom et al. (2024)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9b753b96c7b6/original.json) 中的 `draft.artifact`。

> Quantitative audit of Masoom et al. (2024, Atmos. Meas. Tech. 17, 5525-5549; https://doi.org/10.5194/amt-17-5525-2024, CC BY 4.0) finds five independent mathematical, statistical, and cross-table contradictions in the published version of record (no corrigendum or erratum found): (1) Eq. (8) (p. 5530) for the OLS Angstrom exponent omits both ln() operators in sum(tau_aer,i)*sum(lambda_i), breaking dimensional and wavelength-unit invariance and returning +9109.5 (nm) / -113.3 (um) for exact alpha = 1.3000 (+53777.0 / +92.4 vs. 0.6025 on Dhaka Table 3 AODs), while Eqs. (2)-(3) (p. 5528) overload tau_NO2 across vertical and air-mass-weighted optical depth; (2) Table 3 (p.

## 依据

- [Assessment of the impact of NO 2 contribution on aerosol-optical-depth measurements at several sites worldwide](https://doi.org/10.5194/amt-17-5525-2024)
- [原投稿 #676](https://github.com/Ephemeral6/OpenSciLang/pull/676) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/7e1d2fc11ba5cedb9605bf5c2d45b37fb0568e63/contributions/aerosol-26608502a2d9/no2-aod-ae-quantiles-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
