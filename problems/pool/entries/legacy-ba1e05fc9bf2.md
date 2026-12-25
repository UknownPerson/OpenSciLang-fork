---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-163911
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/103ab5a08b898e6f7437ff659103a50368a0f336/contributions/turbine-ae551b7f523b/dwm-wake-eqs-snr-mann-audit.json
paper: Wind turbine load validation in wakes using wind field reconstruction techniques and nacelle lidar wind retrievals | https://doi.org/10.5194/wes-6-841-2021
kind: 反例
---

# Audit of DWM wake equations, lidar SNR sign, heatmap bounds, and archived Mann CS code

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ba1e05fc9bf2/original.json) 中的 `draft.artifact`。

> Quantitative audit of Conti, Pettas, Dimitrov & Peña (2021, Wind Energy Science 6, 841-866; https://doi.org/10.5194/wes-6-841-2021, CC BY 4.0) identifies five independent mathematical, statistical, and archived-code contradictions in the published version of record (no corrigendum or erratum found): (1) the DWM wake-added turbulence equation Eq. (4) (p. 845, PDF p. 5) replaces radial shear with the mixed second partial derivative |d^2 U_def / (dy dz)| (units m^-2), which vanishes identically on both principal axes (y=0, z=0) and produces a 4-lobed |sin(2*theta)| cloverleaf for any axisymmetric wake, contradicting circularly symmetric Fig. 2b (p. 846, PDF p.

## 依据

- [Wind turbine load validation in wakes using wind field reconstruction techniques and nacelle lidar wind retrievals](https://doi.org/10.5194/wes-6-841-2021)
- [原投稿 #667](https://github.com/Ephemeral6/OpenSciLang/pull/667) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/103ab5a08b898e6f7437ff659103a50368a0f336/contributions/turbine-ae551b7f523b/dwm-wake-eqs-snr-mann-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
