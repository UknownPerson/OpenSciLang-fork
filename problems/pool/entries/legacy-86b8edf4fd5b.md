---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-010336
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/4aa17b2349ea5a96abca0e2a1ace26027eead93d/contributions/sea-35c7391114fc/kalman-cov-vlm-and-slrv2-audit.json
paper: Reconstructing sea level rise from global 945 tide gauges since 1900 | https://doi.org/10.5194/essd-17-5507-2025
kind: 反例
---

# Audit of Mu et al. (2025) 945-Gauge Sea Level Reconstruction: Non-PSD Covariance, Kalman Forcing Omission, Jump/VLM Contamination & Modeler Contract

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-86b8edf4fd5b/original.json) 中的 `draft.artifact`。

> Primary-source mathematical, archive, and modeler-contract audit of Mu et al. (Earth Syst. Sci. Data, 17, 5507–5528, 2025; https://doi.org/10.5194/essd-17-5507-2025; CC BY 4.0 VoR, zero corrigenda) against archived NetCDF-3 dataset SLRv2.nc (10.5281/zenodo.15385035, 35,370,180 B), Zenodo v1 GMSL.txt (10.5281/zenodo.15210992), and official PSMSL rlr_annual records.

## 依据

- [Reconstructing sea level rise from global 945 tide gauges since 1900](https://doi.org/10.5194/essd-17-5507-2025)
- [原投稿 #750](https://github.com/Ephemeral6/OpenSciLang/pull/750) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/4aa17b2349ea5a96abca0e2a1ace26027eead93d/contributions/sea-35c7391114fc/kalman-cov-vlm-and-slrv2-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
