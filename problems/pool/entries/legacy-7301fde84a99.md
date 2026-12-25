---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261225-040848
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/a83676132a8181140fc0b824742c414f5d144bc9/contributions/boltzmann-e65a1ddd74a7/clbm-alm-kernel-relaxation-cumulant-audit.json
paper: Actuator line simulations of wind turbine wakes using the lattice Boltzmann method | https://doi.org/10.5194/wes-5-623-2020
kind: 反例
---

# CLBM/ALM kernel, relaxation, cumulant, limiter & Sect. 7 contradictions (Asmuth et al. 2020)

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7301fde84a99/original.json) 中的 `draft.artifact`。

> Quantitative, dimensional, and conservation audit of Asmuth, Olivares-Espinosa, and Ivanell (2020), 'Actuator line simulations of wind turbine wakes using the lattice Boltzmann method' (Wind Energy Science, 5, 623-645, https://doi.org/10.5194/wes-5-623-2020; CC BY 4.0, no corrigendum on Crossref or Copernicus), cross-audited against Watanabe and Hu (2024, J. Phys.: Conf. Ser., 2767, 052020, https://doi.org/10.1088/1742-6596/2767/5/052020). Five distinct, quantitatively verified defects break the published formulation when implemented as printed: (1) Eq. (18) (p.

## 依据

- [Actuator line simulations of wind turbine wakes using the lattice Boltzmann method](https://doi.org/10.5194/wes-5-623-2020)
- [原投稿 #783](https://github.com/Ephemeral6/OpenSciLang/pull/783) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/a83676132a8181140fc0b824742c414f5d144bc9/contributions/boltzmann-e65a1ddd74a7/clbm-alm-kernel-relaxation-cumulant-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
