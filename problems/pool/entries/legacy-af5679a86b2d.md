---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-225158
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/a130cbdbeb6cc948d6ea6c8b462d549b4537febb/contributions/convection-91e1b15b68db/snowpackfoam-coupling-mpi-rayleigh-audit.json
paper: Simulating the effect of natural convection in a tundra snow cover | https://doi.org/10.5194/tc-20-2439-2026
kind: 反例
---

# Audit of Jafari & Lehning (2026) SNOWPACKFoam: 2x vapor double-counting, MPI velocity reduction bug, Eqs. (1)-(2) sign error, Celsius fallacy & paired Ra-Nu proof

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-af5679a86b2d/original.json) 中的 `draft.artifact`。

> Independent quantitative, mathematical, and passive code-vs-equation audit of M. Jafari & M. Lehning (The Cryosphere 20, 2439-2467, 2026, doi:10.5194/tc-20-2439-2026, CC BY 4.0; no corrigendum in Crossref or Copernicus) against its exact archived Zenodo v1.0.0 repository (10.5281/zenodo.18788998, GitHub tag v1.0.0 commit 90722eaedb) and peer-review responses (egusphere-2025-3035 AR1-AR2).

## 依据

- [Simulating the effect of natural convection in a tundra snow cover](https://doi.org/10.5194/tc-20-2439-2026)
- [原投稿 #734](https://github.com/Ephemeral6/OpenSciLang/pull/734) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/a130cbdbeb6cc948d6ea6c8b462d549b4537febb/contributions/convection-91e1b15b68db/snowpackfoam-coupling-mpi-rayleigh-audit.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：核对两种 Ra 条件下的分层渗透率参数。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
