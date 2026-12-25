---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-184034
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-d338bd9fc0a0/pdf-psf-and-kernel-power-audit.json
paper: Spatial Effects of Phase Dynamics on Oscillators Close to Bifurcation | https://doi.org/10.3390/math11112573
kind: 反例
title_en: On the unit-circle limit cycle, kernel G₃ is spatially uniform. Matching common-noise power makes its reduced phase prediction identical to G₁, isolating the effect of attenuation.
---

# 单位圆极限环上，核 G₃ 在空间上均匀

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a7e934c2609f/original.json) 中的 `draft.artifact`。

> Independent published-PDF audit of Wang and Zhu (Mathematics 2023, 11(11), 2573, doi:10.3390/math11112573), resolving all three primary open limitations of baseline spatial-clustering-confound.json while uncovering two unaddressed mathematical/confound defects and settling the paper's explicit higher-dimensional open question. (1) Published PDF visual verification (all 10 pp.) confirms p. 3 literally prints the wrong frequency omega = sqrt(alpha*(alpha+1)), while Fig. 2's plotted periods (e.g., T = 44.32 at alpha = 0.01) use the true omega = sqrt(alpha*(alpha+2)) (printed formula gives 62.52, off Fig. 2's [0,50] axis).

## 依据

- [Spatial Effects of Phase Dynamics on Oscillators Close to Bifurcation](https://doi.org/10.3390/math11112573)
- [原投稿 #336](https://github.com/Ephemeral6/OpenSciLang/pull/336) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-d338bd9fc0a0/pdf-psf-and-kernel-power-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
