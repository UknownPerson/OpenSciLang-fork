---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-171355
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/d6cd40807f4a1622fe96ddac7eebf27924e5bed7/contributions/ocean-a0b190d88b56/alpha-ui-unit-table-audit.json
paper: Intensified upwelling: normalized sea surface temperature trends expose climate change in coastal areas | https://doi.org/10.5194/os-20-1291-2024
kind: 反例
---

# Counterexample audit of alpha_UI unit invariance, Fig. 4/5/7, and Tables 1-3 in Gutiérrez-Guerra et al. (2024)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7e0c56b0e87b/original.json) 中的 `draft.artifact`。

> Quantitative audit and counterexamples for Gutiérrez-Guerra, Pérez-Hernández, and Vélez-Belchí (2024, Ocean Sci. 20, 1291–1308; DOI 10.5194/os-20-1291-2024; Supplement 10.5194/os-20-1291-2024-supplement) identifying five distinct, reproducible mathematical, dimensional, figure/table, and validation defects: (1) the headline 'a-dimensional' angular index alpha_UI (Abstract p. 1291; Sect. 3.3 p. 1295) forms a dimensionally inhomogeneous inner product (Time^2 + Temperature^2) and is NOT unit-independent — rescaling deg C/decade to deg C/yr collapses CanUS alpha_UI 9.88x (19.84 deg -&gt; 2.01 deg), deg F/decade inflates it +76% (34.91 deg) and reverses CalUS vs.

## 依据

- [Intensified upwelling: normalized sea surface temperature trends expose climate change in coastal areas](https://doi.org/10.5194/os-20-1291-2024)
- [原投稿 #673](https://github.com/Ephemeral6/OpenSciLang/pull/673) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/d6cd40807f4a1622fe96ddac7eebf27924e5bed7/contributions/ocean-a0b190d88b56/alpha-ui-unit-table-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
