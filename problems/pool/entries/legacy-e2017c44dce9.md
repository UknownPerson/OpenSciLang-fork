---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-222110
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/8fa0993341ff9969cfe3288ba10a329dc2f1fc4b/contributions/glacier-c3d30d1556d2/gemb-stability-fac-compaction-audit.json
paper: Glacier Energy and Mass Balance (GEMB): a model of firn processes for cryosphere research | https://doi.org/10.5194/gmd-16-2277-2023
kind: 反例
---

# Audit of Gardner et al. (2023) GEMB v1.0: MO stability bugs, SmbFAC /1000 error, Eq. 7-8 defects & compaction/hysteresis failures

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e2017c44dce9/original.json) 中的 `draft.artifact`。

> Forensic code, equation, and archived-output audit of Gardner, Schlegel, and Larour (2023, Geosci. Model Dev. 16, 2277-2302, doi:10.5194/gmd-16-2277-2023; CC BY 4.0; no corrigendum in Crossref or Copernicus) against ISSM v4.21 r27238 (doi:10.5281/zenodo.7026445), GEMB-MATLAB v0.1 (doi:10.5281/zenodo.6975252), Zenodo model outputs (doi:10.5281/zenodo.7430469), and comparison paper Zolles et al. (2019, The Cryosphere 13, 469-489, ref-36f300909310). Passing controls replicate all 8 Fig.

## 依据

- [Glacier Energy and Mass Balance (GEMB): a model of firn processes for cryosphere research](https://doi.org/10.5194/gmd-16-2277-2023)
- [原投稿 #725](https://github.com/Ephemeral6/OpenSciLang/pull/725) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/8fa0993341ff9969cfe3288ba10a329dc2f1fc4b/contributions/glacier-c3d30d1556d2/gemb-stability-fac-compaction-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：需区分非整数幂产生非数值与程序终止。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
