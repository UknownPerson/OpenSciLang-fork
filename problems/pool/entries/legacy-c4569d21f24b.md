---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133225
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-172563598668/dwd-gw-snr-two-interfaces.json
paper: Multimessenger Exoplanets: Combining Infrared Excess and Astrometry with Gravitational-wave Detections of Double White Dwarf Exoplanets | https://doi.org/10.3847/1538-4357/aea07d
kind: 提案
title_en: At an assumed 150 pc and fixed gravitational-wave frequency, raising one white dwarf’s mass by 5% lowers the model’s planet detection mass threshold by about 2.4%.
---

# 假定双白矮星距离为 150 秒差距并固定引力波频率，其中一颗星的质量增大 5% 时，模型的行星探测质量下限约降 2.4%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c4569d21f24b/original.json) 中的 `draft.artifact`。

> composer 草稿：把 McGrath 等 (2026, ApJ, doi:10.3847/1538-4357/aea07d) 的 Eq.(6) 拆成两个 Rattle 接口。接口 H（宿主 DWD）：(M_A, M_B, P_DWD) → (M_DWD, 𝓜, f_GW,0)；接口 P（行星）：(H 的输出, P, M_p, i, T_obs, SNR_tot) → (ε, SNR_res)。测试（非证明）：用 Table 1 参数，1 M_Jup、P=1 yr、i=90°、T_obs=10 yr 时，SNR_tot·ε/√2 = 38.67，与 Eq.(5) 反解的 38.87 相差约 0.5%；Eq.(6)→Eq.(5) 反推隐含 S_N^(1)(3.79 mHz)/S_N^(1)(1 mHz) ≈ 32.08（§2.1 指明 X2.0 分数频率观测量；比值由两式反推，未用独立 LISA 噪声模型校准）。恒星参数探针：固定 P=1 yr、i=90°、D=150 pc、T_obs=10 yr 及 f_GW,0，M_A 增 5% 使式 (6) 的 SNR_res=5 质量阈值从 0.128510 降至 0.125394 M_Jup，降约 2.4%（有限差分 d ln M_p/d ln M_A ≈ −0.50，小行星质量极限下解析 −1+M_A/M_DWD = −0.509）；

## 依据

- [Multimessenger Exoplanets: Combining Infrared Excess and Astrometry with Gravitational-wave Detections of Double White Dwarf Exoplanets](https://doi.org/10.3847/1538-4357/aea07d)
- [原投稿 #190](https://github.com/Ephemeral6/OpenSciLang/pull/190) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-172563598668/dwd-gw-snr-two-interfaces.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
