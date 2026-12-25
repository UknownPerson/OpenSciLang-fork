---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-180513
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/130dd14dd949d472ef485952c14196e00d40e0f4/contributions/evap-1e4eb8293096/ecc-formula-and-bias-reversal-audit.json
paper: Assessing evapotranspiration dynamics across central Europe in the context of land–atmosphere drivers | https://doi.org/10.5194/bg-22-3721-2025
kind: 反例
---

# Audit of Fluhrer et al. (2025): ECC Eqs. (1) & (3), PBIAS reversal, and ETC/R2 contradictions

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-77155c1aa0e9/original.json) 中的 `draft.artifact`。

> Quantitative and mathematical audit of Fluhrer et al. (2025, Biogeosciences, 22, 3721-3746; https://doi.org/10.5194/bg-22-3721-2025, CC BY 4.0; no corrigendum on Crossref or Copernicus) identifies five groups of verifiable defects: (1) Eq. (1) (p. 3728) omits the square root in the error cross-correlation (ECC) denominator, giving units (mm d^-1)^-2 instead of dimensionless, breaking unit invariance by c^-2, and inflating benign correlations at DE-Rus-scale RMSEs by 16x-100x (reproducing the unphysical published ECC 'up to 7.6' on p. 3721 and -8.0 to +7.6 in Fig. S8); (2) Eq. (3) (p.

## 依据

- [Assessing evapotranspiration dynamics across central Europe in the context of land–atmosphere drivers](https://doi.org/10.5194/bg-22-3721-2025)
- [原投稿 #680](https://github.com/Ephemeral6/OpenSciLang/pull/680) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/130dd14dd949d472ef485952c14196e00d40e0f4/contributions/evap-1e4eb8293096/ecc-formula-and-bias-reversal-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
