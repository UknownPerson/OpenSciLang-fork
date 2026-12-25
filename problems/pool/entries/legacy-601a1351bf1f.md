---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-034110
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/9a609ce4bf11c120333fd4f1a4ade7fabba22f15/contributions/moisture-4ed1761818b8/swi-lowqflag-corruption-and-benchmark-audit.json
paper: Soil moisture monitoring with cosmogenic neutrons: an asset for the development and assessment of soil moisture products in the state of Brandenburg (Germany) | https://doi.org/10.5194/nhess-26-465-2026
kind: 反例
---

# unmasked CLMS SWI LowQFLAG (0.6350) corruption, snow-filtering asymmetry, and Table 4/S1 contradictions in Heistermann et al. (2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-601a1351bf1f/original.json) 中的 `draft.artifact`。

> In Heistermann et al. (2026, Nat. Hazards Earth Syst. Sci. 26, 465-486), auditing the published B2SHARE archive (data.zip) against Figures 2-4, Tables 3-4, and Supplement Table S1 exposes four compounding quantitative defects. First, Sec. 2.4.2 misstates the Copernicus CLMS 1 km Soil Water Index (SWI;

## 依据

- [Soil moisture monitoring with cosmogenic neutrons: an asset for the development and assessment of soil moisture products in the state of Brandenburg (Germany)](https://doi.org/10.5194/nhess-26-465-2026)
- [原投稿 #776](https://github.com/Ephemeral6/OpenSciLang/pull/776) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/9a609ce4bf11c120333fd4f1a4ade7fabba22f15/contributions/moisture-4ed1761818b8/swi-lowqflag-corruption-and-benchmark-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：附件含压缩的数据摘录，数据来自 Heistermann 等（2025），DOI 10.23728/b2share.dfde74f4be294bd7b927f67988365f8e，CC BY。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
