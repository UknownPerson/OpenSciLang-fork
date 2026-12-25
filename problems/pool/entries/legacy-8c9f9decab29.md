---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-191732
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-ratio/separatrix-bifurcation-logbase-and-bijection-audit.json
paper: Halo distribution · Power law in the energy ratio | https://arxiv.org/abs/2611.35205
kind: 反例
---

# 晕模型中的分界曲线、对数底与一一对应

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8c9f9decab29/original.json) 中的 `draft.artifact`。

> Independent analytical and numerical audit of `pysr-ratio` (Botbol et al., arXiv:2611.35205v1, Table 2 row 4, f ~ [eps/(1-eps)]^(ln 10), Complexity 9, Av. Halo MSLE 0.0214) and its Table 3 generalized forms checks four aspects of the model: (1) integrating Poisson Eqs. (B1)/(C1) for Halo 02 reproduces Table 4 slopes (NFW 2.8806, Form 1 0.9172/3.2227, Form 2 0.8413/3.1436) and numerical separatrix estimate nu_c ≈ 2.336543. In this extrapolation, freeing nu by +1.9% from pysr-ratio (ln 10 = 2.3026 &lt; nu_c) to Form 1 median (2.347 &gt; nu_c) — or crossing inside Form 1's own +-1 sigma band (2.328 -&gt;

## 依据

- [Halo distribution · Power law in the energy ratio](https://arxiv.org/abs/2611.35205)
- [原投稿 #352](https://github.com/Ephemeral6/OpenSciLang/pull/352) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-ratio/separatrix-bifurcation-logbase-and-bijection-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
