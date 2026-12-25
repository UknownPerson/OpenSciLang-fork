---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-070903
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-c3bef8f7fc1e/iaerus-geo-rtm-kernel-defects.json
paper: Instantaneous aerosol and surface retrieval using satellites in geostationary orbit (iAERUS-GEO) – estimation of 15 min aerosol optical depth from MSG/SEVIRI and evaluation with reference data | https://doi.org/10.5194/amt-16-2575-2023
kind: 反例
---

# 核对 iAERUS-GEO 辐射传输模型的核函数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5c1fc371b09f/original.json) 中的 `draft.artifact`。

> Audit of Ceamanos et al. (2023, Atmos. Meas. Tech. 16, 2575-2599; iAERUS-GEO) identifies five mathematical and radiative-transfer defects in the published retrieval equations: (1) flipped odd-power signs in the Pade [4/3] approximant R_{4/3} (Eq. B3) create a spurious pole at m*tau = 5.6485 (tau = 0.9659 at 70 deg; 0.7310 at 75 deg), breaching the claimed 99.7% precision for every m*tau &gt; 0.0035, while Eq. (B2) double-counts tau in Eq. (5); (2) Eq. (A20) places the Cox-Munk slope quadratic outside exp(-0.5), giving zero specular sun glint and a divergent integral; (3) Eq. (A22) omits 1/pi^2 (yielding a_s = pi^2*rho_0 &gt; 1 and negative Eq.

## 依据

- [Instantaneous aerosol and surface retrieval using satellites in geostationary orbit (iAERUS-GEO) – estimation of 15 min aerosol optical depth from MSG/SEVIRI and evaluation with reference data](https://doi.org/10.5194/amt-16-2575-2023)
- [原投稿 #640](https://github.com/Ephemeral6/OpenSciLang/pull/640) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-c3bef8f7fc1e/iaerus-geo-rtm-kernel-defects.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
