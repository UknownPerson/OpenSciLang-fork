---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-001501
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/1918e10f7a9163a8aa161ade12fa0bdbe7be2a77/contributions/shallow-ef8c73317dd1/zhou-2020-tmcore-cgrid-square-conservation-audit.json
paper: Extending square conservation to arbitrarily structured C-grids with shallow water equations | https://doi.org/10.5194/gmd-13-581-2020
kind: 反例
---

# Audit Zhou et al. (2020, GMD 13): Lake-at-rest CRK4/CRK3 0/0 NaN, wet-dry negativity, NRK4 Eq. (37)-(44) tau contradiction, topography & L2-norm errors, live TMCORE v1.0 bugs

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e5f48e0d6e03/original.json) 中的 `draft.artifact`。

> Forensic paper- and archived-code audit of Zhou, Feng, Hua & Zhong (2020, Geoscientific Model Development 13, 581-595, doi:10.5194/gmd-13-581-2020; archived Zenodo TMCORE v1.0 doi:10.5281/zenodo.3241647 commit b220beb and GitHub master@1bdbcc9) with cross-paper contract comparison against Buwalda, De Goede, Knepfle & Vuik (2023, Water 15(6), 1165, doi:10.3390/w15061165).

## 依据

- [Extending square conservation to arbitrarily structured C-grids with shallow water equations](https://doi.org/10.5194/gmd-13-581-2020)
- [原投稿 #748](https://github.com/Ephemeral6/OpenSciLang/pull/748) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/1918e10f7a9163a8aa161ade12fa0bdbe7be2a77/contributions/shallow-ef8c73317dd1/zhou-2020-tmcore-cgrid-square-conservation-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
