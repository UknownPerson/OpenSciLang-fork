---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-084159
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-power/pysr-four-model-benchmark.json
paper: Halo distribution · Fixed power of normalized energy | https://arxiv.org/abs/2611.35205
kind: 复核
---

# 比较 PySR 的四个晕模型

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-82e5d9cab30d/original.json) 中的 `draft.artifact`。

> Replication and dynamical phase-space benchmark of Tables 2-4 in Botbol et al. (arXiv:2611.35205v1) under pysr-power (no PySR re-execution or cross-simulation transfer): pysr-power truncates prematurely at 52.42 kpc (0.123 R200m, relative-potential gauge offset ~0.14925); pysr-fitted (exact polytrope n=6.632&gt;5) and untruncated pysr-cutoff (eps0=0.0290, well above finite-horizon bracket eps0_c≈0.0030560112 with cross-quadrature spread 9.16e-10) enter infinite-mass tails;

## 依据

- [Halo distribution · Fixed power of normalized energy](https://arxiv.org/abs/2611.35205)
- [原投稿 #554](https://github.com/Ephemeral6/OpenSciLang/pull/554) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pysr-power/pysr-four-model-benchmark.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
