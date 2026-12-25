---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-161226
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/b24236fce3b4a890e57237f7721ea20fa6a15bdf/contributions/aerosol-eab51c85f08a/mie-4denvar-aod-assimilation-audit.json
paper: How aerosol size matters in aerosol optical depth (AOD) assimilation and the optimization using the Ångström exponent | https://doi.org/10.5194/acp-23-1641-2023
kind: 反例
---

# Mie/4DEnVar negative-radius breakdown, dimensionless sigma_g unit error, and DA audit (Jin et al., ACP 2023)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8b4fae571688/original.json) 中的 `draft.artifact`。

> Published-PDF and Supplement audit of Jin, Henzing, and Segers (Atmos. Chem. Phys. 23, 1641-1660, 2023; doi:10.5194/acp-23-1641-2023; no corrigendum on Crossref/Copernicus). Five verified defects alongside passing Mie and hygroscopicity controls: (1) Exact Bohren-Huffman Mie integration proves A_{650-470}(r_g) has already passed its global minimum at Table 4's fine-mode prior r_b=0.350 um for wet SO4 (RH=0.8: local dA/dr=+0.076 um^-1 &gt; 0, opposite sign to true secant -6.60 um^-1) and BC (dA/dr=+0.050 um^-1 &gt; 0 vs secant -2.06 um^-1), and is 3.6x-12.0x flattened for dry SO4/OC; consequently, Supplement Eqs.

## 依据

- [How aerosol size matters in aerosol optical depth (AOD) assimilation and the optimization using the Ångström exponent](https://doi.org/10.5194/acp-23-1641-2023)
- [原投稿 #661](https://github.com/Ephemeral6/OpenSciLang/pull/661) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/b24236fce3b4a890e57237f7721ea20fa6a15bdf/contributions/aerosol-eab51c85f08a/mie-4denvar-aod-assimilation-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：区分高斯尾部和支持集。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
