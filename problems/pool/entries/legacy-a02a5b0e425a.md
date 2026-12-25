---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-083004
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sparc-rar-2/sparc-rar-ten-model-benchmark.json
paper: Radial acceleration · y = ｜(｜θ₁｜^x + θ₀)｜^θ₂ + x | https://arxiv.org/pdf/2301.04368v2#page=8
kind: 复核
---

# 比较 SPARC 的十种径向加速度关系

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a02a5b0e425a/original.json) 中的 `draft.artifact`。

> At the printed Table 1 parameters, all ten limiting-slope rows of Table B1 in arXiv:2301.04368v2 are reproduced. For rank 2 the base |θ1| = 0.64 is below 1, so the exponential dies out and y tends to x + 0.9964: slope 1, not infinity. The rank 2 slope is negative below its cusp at x ≈ 0.02252 and positive above it. For x ≥ 0.05, ranks 1, 5, 6, 8 and 9 give g_obs &lt; g_bar over part of the data range. Two entries of row B1-2 fail at special parameter values that the fit does not use.

## 依据

- [Radial acceleration · y = ｜(｜θ₁｜^x + θ₀)｜^θ₂ + x](https://arxiv.org/pdf/2301.04368v2#page=8)
- [原投稿 #564](https://github.com/Ephemeral6/OpenSciLang/pull/564) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sparc-rar-2/sparc-rar-ten-model-benchmark.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
