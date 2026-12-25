---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-180124
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/acoustic-a552bf4ade14/mkdv-zk-poisson-maxwell-and-plots-audit.json
paper: Traveling Wave Solutions for Time-Fractional mKdV-ZK Equation of Weakly Nonlinear Ion-Acoustic Waves in Magnetized Electron–Positron Plasma | https://doi.org/10.3390/sym15020361
kind: 反例
title_en: Taking equation (5) literally gives a different power of time than equation (10). Even using (10), equation (36) leaves a PDE residual of +8.140855 at one smooth point.
---

# 按式 (5) 的字面极限所得时间幂次与式 (10) 不同

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b26125aed053/original.json) 中的 `draft.artifact`。

> Audit of Alabedalhadi et al. (Symmetry 2023, 15, 361). The literal limit in Eq. (5) gives t^(2−η)u′/Γ(α+1) for i≥1, whereas Eq. (10) uses t^(1−η). The reduction with Eq. (11) assumes the latter. Under that reading Eq. (36) still leaves a PDE residual of +8.140855 at a smooth test point. Independent spatial differentiation corrects the parity and signs in Poisson expressions (33) and (38). A gradient field determines ∂B/∂t=0 on smooth regions, leaving static magnetic data undetermined. Eight published trough locations disagree with Eq. (11) under the stated slice assumption. A linear-in-time candidate fits them to within 0.001, without identifying any plotting code.

## 依据

- [Traveling Wave Solutions for Time-Fractional mKdV-ZK Equation of Weakly Nonlinear Ion-Acoustic Waves in Magnetized Electron–Positron Plasma](https://doi.org/10.3390/sym15020361)
- [原投稿 #313](https://github.com/Ephemeral6/OpenSciLang/pull/313) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/acoustic-a552bf4ade14/mkdv-zk-poisson-maxwell-and-plots-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
