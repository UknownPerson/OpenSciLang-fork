---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-232223
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/5df7c9f98216b336a7f7f779c063da06a2e7fb92/contributions/shallow-0a774e016cc3/yoshimura-2022-dfs-swe-equations-tables-wetdry-audit.json
paper: Improved double Fourier series on a sphere and its application to a semi-implicit semi-Lagrangian shallow-water model | https://doi.org/10.5194/gmd-15-2561-2022
kind: 反例
---

# Audit Yoshimura (2022, GMD 15): DFS Eq. (64)/(94)/(101)/(B10-B11)/(I6)/(I14) errors, Supplement Table S2 energy-as-mass mislabeling, Helmholtz cache bug, and lake-at-rest / wet-dry probe

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b1e3a8366e91/original.json) 中的 `draft.artifact`。

> Forensic paper-, source-code-, and archive-data audit of Yoshimura (2022, GMD 15, 2561-2597; Supplement ZIP 10.5194/gmd-15-2561-2022-supplement; MRI-JMA archive Yoshimura_DFS_SW_Testcase: 138 STDOUT logs, 56 norm.nc HDF5 files, and Williamson 1 data.nc) establishing seven primary discrepancies alongside six verified passing controls: (1) Eq. (64) (p. 2572) applies unmodified F_m to both odd and even rows of both 9-diagonal vector DFS least-squares systems, omitting the mandatory even-row sign alternation S=diag(+1,-1,...) implemented in uv2divrot_dfs.F90:166-184 (61.78% and 255.34% relative errors at m=3, N=10 vs 2.22e-16 and 5.00e-16 when corrected); (2) Eq. (94) (p.

## 依据

- [Improved double Fourier series on a sphere and its application to a semi-implicit semi-Lagrangian shallow-water model](https://doi.org/10.5194/gmd-15-2561-2022)
- [原投稿 #738](https://github.com/Ephemeral6/OpenSciLang/pull/738) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/5df7c9f98216b336a7f7f779c063da06a2e7fb92/contributions/shallow-0a774e016cc3/yoshimura-2022-dfs-swe-equations-tables-wetdry-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
