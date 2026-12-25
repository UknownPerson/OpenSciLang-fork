---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-091028
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-fitted/super-plummer-infinite-mass-and-intercept-audit.json
paper: Halo distribution · Free exponent in the energy power law | https://arxiv.org/abs/2611.35205
kind: 反例
---

# 超 Plummer 模型的总质量与截距

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8aa4436c4dc5/original.json) 中的 `draft.artifact`。

> Independent analytical and numerical audit of `pysr-fitted` (Botbol et al., arXiv:2611.35205v1, Table 2 row 3, f ~ eps^nu, nu = 5.132 +/- 0.019, C = 0.391 fixed by units, Complexity 4, Score 0.849, Av. Halo MSLE 0.483 &gt; 0.170) establishes four structural defects: (1) setting mu = 0 in Eq. (21) makes `pysr-fitted` an exact regular Lane-Emden polytrope of index n = nu + 3/2 = 6.632 +/- 0.019, sitting 1.632 above the Chandrasekhar/Plummer critical boundary n = 5 (nu = 3.5); Eq.

## 依据

- [Halo distribution · Free exponent in the energy power law](https://arxiv.org/abs/2611.35205)
- [原投稿 #525](https://github.com/Ephemeral6/OpenSciLang/pull/525) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-fitted/super-plummer-infinite-mass-and-intercept-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
