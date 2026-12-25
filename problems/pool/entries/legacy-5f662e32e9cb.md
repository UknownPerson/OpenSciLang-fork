---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-040904
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/9d6422b0218f76d54acef08237578c77b578e196/contributions/aerosol-349ddfa40ff6/viirs-nighttime-aod-partition-and-contract-audit.json
paper: Intercomparison of nighttime aerosol optical depth retrievals from both reflectance-based and city light-based methods using VIIRS DNB data | https://doi.org/10.5194/amt-19-7487-2026
kind: 反例
---

# VIIRS nighttime AOD partition MSE impossibility, Table 1 non-monotonicity & 2019/2026 contract incompatibilities

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5f662e32e9cb/original.json) 中的 `draft.artifact`。

> In Schlief et al. (2026, Atmos. Meas. Tech. 19, 7487-7503; cross-audited against Zhang et al., 2019, AMT 12, 3209-3222), four quantitative counterexamples and contract incompatibilities break the reported validation and radiative-transfer claims. First, for the primary SD=0.01/CF=0.2 lunar AERONET validation (Table 1, Fig. 3c, Fig. 6b: N=78, RMSE=0.30, MAE=0.192, Bias=+0.032), both Sec. 4.2 subgroup partitions drop one pair without disclosure (41 waning + 36 waxing = 77; 5 &lt;0.85 + 72 &gt;0.85 = 77) and are algebraically incompatible with RMSE=0.30 across full half-ULP bounds (combined RMSE_77=0.2354, upper bound 0.2404 &lt; 0.295).

## 依据

- [Intercomparison of nighttime aerosol optical depth retrievals from both reflectance-based and city light-based methods using VIIRS DNB data](https://doi.org/10.5194/amt-19-7487-2026)
- [原投稿 #784](https://github.com/Ephemeral6/OpenSciLang/pull/784) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/9d6422b0218f76d54acef08237578c77b578e196/contributions/aerosol-349ddfa40ff6/viirs-nighttime-aod-partition-and-contract-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：两种处理下亏月 RMSE 都高于盈月，需核对所谓排序反转。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
