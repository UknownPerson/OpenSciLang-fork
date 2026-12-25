---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-193149
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/bec72d2e7c3c648cf62254f4bad47154d45012eb/contributions/ocean-0707e3bbbd16/muse-gradient-metric-sentinel-leakage-audit.json
paper: Multi-satellite U-Net for high-resolution sea surface temperature reconstruction | https://doi.org/10.5194/os-22-4033-2026
kind: 反例
---

# Audit Eq. (2) loss units, spherical gradient metric, 14.24 C land sentinel, Table 3/4 arithmetic, and Zenodo L3S leakage in Zhao et al. (2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-47b4a255eb46/original.json) 中的 `draft.artifact`。

> Quantitative audit of Zhao et al. (2026, Ocean Science 22, 4033-4047; https://doi.org/10.5194/os-22-4033-2026, CC BY 4.0) and its sole archived Zenodo code/CSV release (v0.0.1, https://doi.org/10.5281/zenodo.16056414, inspected strictly read-only; no corrigendum or erratum found on Crossref or Copernicus) identifies five substantive quantitative, physical, and reproducibility defects: (1) training loss Eq. (2) (Sect. 3.3, p. 4037) assigns gamma_1 = 1 dimensionless and gamma_2 = 5 'inverse-gradient units' to make L dimensionless, which is dimensionally impossible (gamma_1*MSE(T) is degC^2, gamma_2*MSE(|grad_xy T|) is degC km^-1;

## 依据

- [Multi-satellite U-Net for high-resolution sea surface temperature reconstruction](https://doi.org/10.5194/os-22-4033-2026)
- [原投稿 #695](https://github.com/Ephemeral6/OpenSciLang/pull/695) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/bec72d2e7c3c648cf62254f4bad47154d45012eb/contributions/ocean-0707e3bbbd16/muse-gradient-metric-sentinel-leakage-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：按数据版本复核训练和评估样本是否交叉。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
