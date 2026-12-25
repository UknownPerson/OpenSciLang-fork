---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-141736
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pulsar-225330b9e0b0/wideband-toa-units.json
paper: Revisiting wideband pulsar timing measurements | https://doi.org/10.1093/mnras/stag444
kind: 提案
title_en: In preprint v3, differentiating the pulsar phase in Eq. (2) with respect to dispersion measure gives the opposite sign to Eq. (26b). The published version remains unchecked.
---

# 预印本第 3 版中，按式（2）对色散量求脉冲相位的导数，所得符号与式（26b）相反

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a65ae5aa799c/original.json) 中的 `draft.artifact`。

> 读者复核：以 arXiv:2512.01288v3（CC BY 4.0，2026-03-04，与 MNRAS DOI 10.1093/mnras/stag444 同题；出版版页面 403 未读到）为底本，把图 5 的观测量（宽带 TOA 与 DM 的测量不确定度）回溯到 §2 式(1)-(7)、式(11)/(20) 和附录 C 式(25)-(32)。单位链：相位 φ 以周（cycle）计（式(5) 的 exp[-2πikφ] 要求），F̄ 为观测历元的站心脉冲频率 [Hz]，t_arr = t_obs + F̄^{-1}φ0 [s]（式(3)），D 为 DM [pc cm^-3]，κ D F̄ ν^-2 为无量纲周数。σ_tarr = σ_φ0/F̄（式(32)）和 σ_D 都是在高 S/N 高斯近似下由 Hessian 推出的模型量，不是直接读数。周期/频率：论文只给 P_s∼4.93 ms（§4），计时模型用 F0、F1（自转频率及其一阶导数）；F̄ 与 F0 含义不同（站心历元值 vs 计时模型参数），正文未给出 F1 数值；星历见补充材料与 Rana et al. (2025)，本次均未读取。

## 依据

- [Revisiting wideband pulsar timing measurements](https://doi.org/10.1093/mnras/stag444)
- [原投稿 #208](https://github.com/Ephemeral6/OpenSciLang/pull/208) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pulsar-225330b9e0b0/wideband-toa-units.json)。原作者列出的 15 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
