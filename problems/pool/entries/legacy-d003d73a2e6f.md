---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-180557
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/77d1d96e6a616de5ee5e791c069b2cc7dee7307d/contributions/voltage-attack/nonohmic-regimes-and-runtime-audit.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law
kind: 反例
---

# Multi-regime non-Ohmic counterexamples and circuit_io runtime audit

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d003d73a2e6f/original.json) 中的 `draft.artifact`。

> Five non-duplicating quantitative counterexample families against linear Ohmic V = IR and the OpenSciLang DC circuit kernel/runtime at dea53ea7: (1) Stefan-Boltzmann radiative-convective pure-tungsten self-heating (circuit(1, 16, 0) = 16 V vs 238.37 V at 2849 K, +1389.8%, resolving linear-TCR divergence while hitting tungsten melting at 2 A); (2) self-heated NTC thermistor negative differential resistance (dV/dI &lt; 0 above 53.93 C: doubling/tripling I from 1 A to 2 A/3 A drops V from 3.305 V to 3.019 V/2.691 V while circuit predicts 10 -&gt; 20 -&gt; 30 V, plus exact dual-current iso-voltage non-injectivity);

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law)
- [原投稿 #684](https://github.com/Ephemeral6/OpenSciLang/pull/684) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/77d1d96e6a616de5ee5e791c069b2cc7dee7307d/contributions/voltage-attack/nonohmic-regimes-and-runtime-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
