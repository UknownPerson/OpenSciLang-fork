---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-195842
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/39780f2c6bb93b610c6b9d60171f8dcae3857794/contributions/glacier-08d91912fc21/sia-uncertainty-and-netcdf-audit.json
paper: Understanding slow glacier flow under climate change: A case study on Vernagtferner, Austria | https://doi.org/10.5194/tc-20-2531-2026
kind: 反例
---

# Audit SIA surface-velocity formula, uncertainty propagation, 369-d baseline, and NetCDF georeferencing in Dobler et al. (2026)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-42b158233fbc/original.json) 中的 `draft.artifact`。

> Primary-source audit of Dobler et al. (The Cryosphere, 20, 2531–2555, 2026; DOI 10.5194/tc-20-2531-2026; CC BY 4.0 VoR, no corrigendum) together with its archived PANGAEA (10.1594/PANGAEA.982940) and Zenodo (10.5281/zenodo.17590496) datasets establishes five quantitatively verified defects alongside five passing controls: (1) SIA model (Sect. 3.5, Eqs. 1–4, Table 2, Fig. 5): Eq. (1) models total surface velocity for direct stake comparison, yet Eq. (2) writes—and our Zenodo DEM+bed reproduction of all Fig.

## 依据

- [Understanding slow glacier flow under climate change: A case study on Vernagtferner, Austria](https://doi.org/10.5194/tc-20-2531-2026)
- [原投稿 #700](https://github.com/Ephemeral6/OpenSciLang/pull/700) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/39780f2c6bb93b610c6b9d60171f8dcae3857794/contributions/glacier-08d91912fc21/sia-uncertainty-and-netcdf-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
