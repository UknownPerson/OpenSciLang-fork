---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-195904
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/665c9f521960cfd1be64436010dcc4f18dd481b7/contributions/cloud-c88e9c9afe07/crh-heat-capacity-gradient-iwp-audit.json
paper: Ice crystal complexity leads to weaker ice cloud radiative heating in idealized single-column simulations | https://doi.org/10.5194/acp-25-8943-2025
kind: 反例
---

# Audit of cp=1080 bias, staggered np.gradient CRH, [1:] CRH_bar shift, and IWP inflation in Sepulveda Araya et al. (ACP 2025)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-6a171ad4578e/original.json) 中的 `draft.artifact`。

> Quantitative code-and-data audit of E. I. Sepulveda Araya, S. C. Sullivan, and A. Voigt (Atmos. Chem. Phys. 25, 8943-8958, 2025, https://doi.org/10.5194/acp-25-8943-2025; CC BY 4.0; zero published corrigenda/errata per Crossref and Copernicus landing page). Reconstructing the archived CRH matrices (Zenodo 10.5281/zenodo.13932430) directly from the raw ecRad v1.5.0 radiative fluxes and archived post-processing code (Zenodo 10.5281/zenodo.13932540;

## 依据

- [Ice crystal complexity leads to weaker ice cloud radiative heating in idealized single-column simulations](https://doi.org/10.5194/acp-25-8943-2025)
- [原投稿 #702](https://github.com/Ephemeral6/OpenSciLang/pull/702) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/665c9f521960cfd1be64436010dcc4f18dd481b7/contributions/cloud-c88e9c9afe07/crh-heat-capacity-gradient-iwp-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
