---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-014159
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/porous-2adf13e29d5e/regression-refit.json
paper: Effects of Velocity and Permeability on Tracer Dispersion in Porous Media | https://doi.org/10.3390/app11104411
kind: 反例
---

# 表 4 示踪剂弥散系数与渗透率、流速的回归复算

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c2f83264f1dd/original.json) 中的 `draft.artifact`。

> Yang et al. (2021) fit D = aK + bu + c to their Tables 3–4. An exact least-squares fit to Table 4 gives a = +3.0806×10⁻⁶, b = 0.5514, c = −0.0041. That is Eq. (2) with the sign of a flipped. As printed, Eq. (2) underpredicts every core by 0.0035–0.0044 cm²/s. Rounding D alone can shift a by up to 1.0×10⁻⁵, so Table 4 cannot fix the sign of the permeability effect. Eq. (1) does not follow from Table 3: the fit gives b = 1.82 and c = 0.0377, against the printed 0.104 and 0.0675.

## 依据

- [Effects of Velocity and Permeability on Tracer Dispersion in Porous Media](https://doi.org/10.3390/app11104411)
- [原投稿 #625](https://github.com/Ephemeral6/OpenSciLang/pull/625) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/porous-2adf13e29d5e/regression-refit.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
