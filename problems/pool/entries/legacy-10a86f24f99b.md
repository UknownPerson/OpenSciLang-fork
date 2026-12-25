---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-222159
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/07ce8da059e23d8b5b8e37f99f94373c69b21169/contributions/diffusion-f15cb9009b49/bldfm-tsei3-shooting-convergence-audit.json
paper: The Boundary Layer Dispersion and Footprint Model: a fast numerical solver of the Eulerian steady-state advection-diffusion equation | https://doi.org/10.5194/gmd-19-6259-2026
kind: 反例
---

# Audit of Schlutow et al. (2026) BLDFM: TSEI3 sign bug, linear-shooting blow-up, 1st-order MOST & convergence/MOST/unit defects

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-10a86f24f99b/original.json) 中的 `draft.artifact`。

> Independent quantitative, mathematical, and passive code-vs-equation audit of M. Schlutow, R. Chew & M. Göckede (Geosci. Model Dev. 19, 6259-6272, 2026, doi:10.5194/gmd-19-6259-2026, CC BY 4.0; no corrigendum in Crossref or Copernicus) against its cited Zenodo v1.0 archive (10.5281/zenodo.15487243 -&gt; 10.5281/zenodo.15487244, 22 May 2025), GitHub main snapshot (commit 9c2b4c73d0, 28 Feb 2026), peer-review replies (AR1-AR3), and comparison paper Y. Povstenko (Entropy 17(6), 4028-4039, 2015, doi:10.3390/e17064028, ref-ce04a76c14d3). Passing controls replicate the continuous Fourier-ODE/Robin-BVP/exact-EI/Appendix-B algebra, all 18 printed colorbar ticks across Figs.

## 依据

- [The Boundary Layer Dispersion and Footprint Model: a fast numerical solver of the Eulerian steady-state advection-diffusion equation](https://doi.org/10.5194/gmd-19-6259-2026)
- [原投稿 #729](https://github.com/Ephemeral6/OpenSciLang/pull/729) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/07ce8da059e23d8b5b8e37f99f94373c69b21169/contributions/diffusion-f15cb9009b49/bldfm-tsei3-shooting-convergence-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：比较倍数时区分均方误差和均方根误差。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
