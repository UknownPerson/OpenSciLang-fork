---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-084909
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-power/polytrope-subvirial-truncation-and-intercept-audit.json
paper: Halo distribution · Fixed power of normalized energy | https://arxiv.org/abs/2611.35205
kind: 反例
---

# 多方模型的次维里状态与截断

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-aee8a4d00d5d/original.json) 中的 `draft.artifact`。

> Independent analytical and numerical audit of `pysr-power` (Botbol et al., arXiv:2611.35205v1, Table 2 row 2, f ~ eps^(ln 10), C = 0.391 fixed by units, Complexity 2, Score 0.029, Av. Halo MSLE 2.658 &gt; 0.170) establishes four structural defects: (1) setting mu = 0 in Eqs. (21) and (25) reduces 2F1 identically to 1, proving `pysr-power` is a regular Lane-Emden polytrope of index n = ln 10 + 3/2 = 3.8026 &lt; 5 with a flat central core (gamma_in = 0, finite hat_rho(0) = 38.23) and a strictly monotonically decreasing radial velocity dispersion hat_sigma_r^2(Psi) = Psi / (ln 10 + 5/2) (max at r = 0, hat_sigma_r(0) = 0.4563, lacking the central inversion and r_s peak);

## 依据

- [Halo distribution · Fixed power of normalized energy](https://arxiv.org/abs/2611.35205)
- [原投稿 #523](https://github.com/Ephemeral6/OpenSciLang/pull/523) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-power/polytrope-subvirial-truncation-and-intercept-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
