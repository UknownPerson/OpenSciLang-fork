---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-031520
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/02b28bcc76f988480c4f0e771fbc7bc1fe11fa31/contributions/porous-ccb457f1afa7/kmec-2024-unsaturated-semicontinuum-audit.json
paper: Modeling 2D gravity-driven flow in unsaturated porous media for different infiltration rates | https://doi.org/10.5194/hess-28-4947-2024
kind: 反例
---

# Audit Kmec & Sir (2024, HESS 28): Eq. (8) / main.py double-negated bottom vacuum sink (23x-58x, S&lt;0.01), silent 56%-63% top-flux clamping, Eq.

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f33ab5bd585d/original.json) 中的 `draft.artifact`。

> Forensic audit of J. Kmec and M. Šír (2024, Hydrol. Earth Syst. Sci. 28, 4947-4970, https://doi.org/10.5194/hess-28-4947-2024, published CC BY 4.0), verified passively against the published XML, PDF, figures, archived Python solver (Zenodo 10.5281/zenodo.10117915: main.py, retention_curves.py, random_perm_defined.npy), archived 1D and 2D simulation arrays (Zenodo 10.5281/zenodo.13768956: 1D.zip and 2D_part3.zip), and comparison editorial ref-2a835a2eff08 (A. Younes, M. Fahs & P. Ackerer 2021, Water 13(8), 1088, https://doi.org/10.3390/w13081088).

## 依据

- [Modeling 2D gravity-driven flow in unsaturated porous media for different infiltration rates](https://doi.org/10.5194/hess-28-4947-2024)
- [原投稿 #773](https://github.com/Ephemeral6/OpenSciLang/pull/773) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/02b28bcc76f988480c4f0e771fbc7bc1fe11fa31/contributions/porous-ccb457f1afa7/kmec-2024-unsaturated-semicontinuum-audit.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
