---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-083449
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/e43519dfc7efb6d1d5af971bddabbf9567201d4f/contributions/turbine-9e33551bd8a5/gaussian-wake-integration-audit.json
paper: Direct integration of non-axisymmetric Gaussian wind-turbine wake including yaw and wind-veer effects | https://doi.org/10.5194/wes-10-511-2025
kind: 反例
---

# non-axisymmetric Gaussian wake integration equations and REWS.py counterexamples

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a8815f96df10/original.json) 中的 `draft.artifact`。

> Quantitative audit of Ali, Ouro & Stallard (2025, Wind Energy Science 10, 511-533; https://doi.org/10.5194/wes-10-511-2025, CC BY 4.0) and its Zenodo Python archive (https://doi.org/10.5281/zenodo.14622149, REWS.py & README.md; no corrigendum/erratum found) identifies seven reproducible mathematical, numerical, and methodological defects: (1) Eq. (24) (p. 516; README.md line 94) prints sqrt(2(1-a^2)) instead of sqrt(2(1+a^2)) in generalized Owen's T Omega(h,a,b), giving +22.82% error at a=0.5 and crashing (1-a^2&lt;=0) on 124/128 (96.88%) of Table 2 Moderate-High veer cases (10/128 Small-Moderate), while Eq.

## 依据

- [Direct integration of non-axisymmetric Gaussian wind-turbine wake including yaw and wind-veer effects](https://doi.org/10.5194/wes-10-511-2025)
- [原投稿 #818](https://github.com/Ephemeral6/OpenSciLang/pull/818) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/e43519dfc7efb6d1d5af971bddabbf9567201d4f/contributions/turbine-9e33551bd8a5/gaussian-wake-integration-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
