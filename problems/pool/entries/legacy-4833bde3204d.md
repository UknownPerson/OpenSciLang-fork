---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-154618
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/80eba276d247f05d5c8e00542a42666a5b255411/contributions/turbulence-2b1e26a3e404/efb-closure-realizability-and-sign-audit.json
paper: On dissipation timescales of the basic second-order moments: the effect on the energy and flux budget (EFB) turbulence closure for stably stratified turbulence | https://doi.org/10.5194/npg-31-395-2024
kind: 反例
---

# Audit EFB closure realizability, Eq. (39) sign, budget signs, and 3D dissipation

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4833bde3204d/original.json) 中的 `draft.artifact`。

> Audit of E. Kadantsev et al., Nonlinear Processes in Geophysics 31, 395-408 (2024), https://doi.org/10.5194/npg-31-395-2024 (published CC BY 4.0 PDF + JATS XML read in full; Crossref and Copernicus landing page confirm zero corrigenda). While Table 1's averaging times exactly satisfy T*U/H = 2400 across all 10 DNS runs and Fig. 3's linear inversion (1.025/1.25 = 0.82, -1/1.25 = -0.80) is algebraically exact, we identify four concrete quantitative defects: (1) Eq. (39) and Table 2 Row 12 (p. 405, PDF p. 11) print a flipped minus sign in the exponential exp(-(C_Pr - C2^{tau F})*z/L) = exp(-0.03*z/L), directly contradicting Eqs. (35)-(37) (exact exponent +0.03*z/L) and Fig.

## 依据

- [On dissipation timescales of the basic second-order moments: the effect on the energy and flux budget (EFB) turbulence closure for stably stratified turbulence](https://doi.org/10.5194/npg-31-395-2024)
- [原投稿 #657](https://github.com/Ephemeral6/OpenSciLang/pull/657) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/80eba276d247f05d5c8e00542a42666a5b255411/contributions/turbulence-2b1e26a3e404/efb-closure-realizability-and-sign-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
