---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-183600
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-01baa3d6b138/pdf-verification-and-eq15-reversal.json
paper: Subharmonic bifurcation in an asymmetric multi-stable impact oscillator | https://doi.org/10.1088/1742-6596/3370/1/012009
kind: 反例
title_en: The contributor’s reading of equation (15) reverses time within each segment. In a deeper left well at n = 2, it changes the calculated threshold from about 2,256 to 558.
---

# 按投稿者对式 (15) 的解读，各段内时间倒行

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-73c0abc84b98/original.json) 中的 `draft.artifact`。

> Contributor audit of the IOP PDF of Sun, Li, Jiang, and Cui (J. Phys.: Conf. Ser. 3370 (2026) 012009, doi:10.1088/1742-6596/3370/1/012009), addressing baseline asymmetric-impact-energy.json Limitation #9 (unverified official PDF) and Section 7 (unexecuted revised script), with four reported issues. The contributor’s high-resolution visual inspection of printed pp. 1-6 (PDF pp. 2-7) confirms published Eq. (8) literally prints -2*rho*y_0^2 with no equipotential hypothesis V_5(-x_3*)=V_1(x_1*), and pinpoints a double substitution error in published Eq. (10) (inserting -T/2 inside cos without shifting y(t) or transforming sin(omega*t)), causing Eq. (11) and Eq.

## 依据

- [Subharmonic bifurcation in an asymmetric multi-stable impact oscillator](https://doi.org/10.1088/1742-6596/3370/1/012009)
- [原投稿 #332](https://github.com/Ephemeral6/OpenSciLang/pull/332) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-01baa3d6b138/pdf-verification-and-eq15-reversal.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
