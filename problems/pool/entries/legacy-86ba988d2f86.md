---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-171251
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/15288c0c3278d8ff3db87a0e6e9d85243a92b863/contributions/moisture-6b1889c9bd4d/smap-lag-index-shift-and-swi-audit.json
paper: Quantifying the potential of using Soil Moisture Active Passive (SMAP) soil moisture variability to predict subsurface water dynamics | https://doi.org/10.5194/hess-29-215-2025
kind: 反例
---

# Audit SMAP lag index-shift, SWI date corruption, and T_opt off-by-one in Nayak et al. (2025)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-86ba988d2f86/original.json) 中的 `draft.artifact`。

> Primary-source and archived-Zenodo audit (kind=counterexample, AI-assisted, with unbuilt static Rattle/AnTT SWI step contract, rattle_build_executed: false) of Nayak et al. (Hydrol. Earth Syst. Sci., 29, 215–244, 2025, https://doi.org/10.5194/hess-29-215-2025) and its Zenodo archive (https://doi.org/10.5281/zenodo.8145252). Five quantitative defects are verified: (CE1) All time-lagged cross-correlation analyses (Abstract p. 215; §§4.1–4.2, 5.1, 6.1, 7; Figs. 5, 7b, 10b, A7, A8;

## 依据

- [Quantifying the potential of using Soil Moisture Active Passive (SMAP) soil moisture variability to predict subsurface water dynamics](https://doi.org/10.5194/hess-29-215-2025)
- [原投稿 #670](https://github.com/Ephemeral6/OpenSciLang/pull/670) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/15288c0c3278d8ff3db87a0e6e9d85243a92b863/contributions/moisture-6b1889c9bd4d/smap-lag-index-shift-and-swi-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：复核内嵌数据及派生表格的版本与来源。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
