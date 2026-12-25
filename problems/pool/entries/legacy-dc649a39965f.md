---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-183429
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/37744fb1f7ee1a6e783f4f0a804c4a6140b26c8b/contributions/sea-3fcb4fc4c165/wind-trend-units-figc2-swap-table2-ci-audit.json
paper: The acceleration of sea-level rise along the coast of the Netherlands started in the 1960s | https://doi.org/10.5194/os-19-991-2023
kind: 反例
---

# Audit Keizer et al. (2023): wind-trend unit bug, Fig. C2 swap, Table 2 CI inflation

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-dc649a39965f/original.json) 中的 `draft.artifact`。

> In Keizer et al. (2023, Ocean Sci. 19, 991-1007; Zenodo v1.1 deposit 10.5281/zenodo.7994728), four substantive quantitative and code-vs-paper defects are independently verified. (1) Sect. 4.2 (p. 996) reports wind-driven SLR trends of 0.73 and 1.01 mm yr^-1 (1953-2003) and 0.42 and 0.73 mm yr^-1 (1900-2011) for TrNtW and TrNtPd; tables_and_numbers.ipynb (Cells 21-23) actually averages 1836-2022 mean-centered cubic sea-level HEIGHT anomalies in cm (+0.7271, +1.0119, +0.4208, +0.7310 cm) and prints them as mm yr^-1 rates. True OLS slopes of the same cubic WindInfluence.csv trajectories are 0.1242, 0.1341, 0.1336, and 0.1366 mm yr^-1 (3.15x-7.54x smaller;

## 依据

- [The acceleration of sea-level rise along the coast of the Netherlands started in the 1960s](https://doi.org/10.5194/os-19-991-2023)
- [原投稿 #685](https://github.com/Ephemeral6/OpenSciLang/pull/685) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/37744fb1f7ee1a6e783f4f0a804c4a6140b26c8b/contributions/sea-3fcb4fc4c165/wind-trend-units-figc2-swap-table2-ci-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：逐项对照表格数据及版本。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
