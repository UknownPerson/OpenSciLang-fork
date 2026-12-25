---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-083351
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/6b70a235abeff70972b86c91e1958f584c515dae/contributions/glacier-3da2765d032c/wavi-mitgcm-coupled-interface-audit.json
paper: Exploring Thwaites Glacier over the 20th century using a coupled ice-ocean model | https://doi.org/10.5194/tc-20-7209-2026
kind: 反例
---

# audit(glacier-3da2765d032c): WAVI-MITgcm grounding-line conservation, calendar, and flotation counterexamples

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-21ea86e28c83/original.json) 中的 `draft.artifact`。

> In Bett et al. (2026, The Cryosphere 20, 7209-7236) and its archived WAVI-MITgcm coupled code (Zenodo 10.5281/zenodo.24559809, 10.5281/zenodo.11389948, 10.5281/zenodo.11394744), four quantitative coupled-interface counterexamples violate physical conservation, calendar synchronization, and domain contracts: (1) To enforce Sec. 3.2's no-melt rule on partially grounded cells, MITgcm shelfice_thermodynamics.F (L845-887) multiplies freshWaterFlux by (1 - CEILING(Coup_float)) but omits that factor on shelfIceHeatFlux, shelficeForcingT, and shelficeForcingS;

## 依据

- [Exploring Thwaites Glacier over the 20th century using a coupled ice-ocean model](https://doi.org/10.5194/tc-20-7209-2026)
- [原投稿 #815](https://github.com/Ephemeral6/OpenSciLang/pull/815) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/6b70a235abeff70972b86c91e1958f584c515dae/contributions/glacier-3da2765d032c/wavi-mitgcm-coupled-interface-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
