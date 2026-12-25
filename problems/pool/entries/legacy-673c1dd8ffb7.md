---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-091028
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-cutoff/cutoff-log-isothermal-backfire-and-asymptotics-audit.json
paper: Halo distribution · Energy ratio with exponential suppression | https://arxiv.org/abs/2611.35205
kind: 反例
---

# 暗物质晕模型的截断尺度与等温极限

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-673c1dd8ffb7/original.json) 中的 `draft.artifact`。

> Independent analytical and numerical audit of `pysr-cutoff` (Botbol et al., arXiv:2611.35205v1, Table 2 row 5, f ~ [eps/(1-eps)]^(ln 10) * exp(-eps_0/eps), C = (2.134 +/- 0.092)e-3, eps_0 = 0.0290 +/- 0.0046, Complexity 13, Score 0.219, Av. Halo MSLE 0.0170) and Table 3 Form 3 (nu = 2.276 +/- 0.033, eps_0 = 0.0357 +/- 0.0081, MSLE 0.0168) checks how weakly bound particles affect a self-consistent spherical, isotropic model. At zero cutoff the solution reaches zero near 62.49 Mpc for the printed ratio normalization and 59.28 Mpc when C stays at 0.002134. Both printed cutoff models retain positive potential through rhat = 10^10.

## 依据

- [Halo distribution · Energy ratio with exponential suppression](https://arxiv.org/abs/2611.35205)
- [原投稿 #526](https://github.com/Ephemeral6/OpenSciLang/pull/526) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-cutoff/cutoff-log-isothermal-backfire-and-asymptotics-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
