---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-234858
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/24797e92afa97ad5ceb4fece54d2ebcb14886363/contributions/fluid-7a7311f380b7/pynaert-2025-awesim-equations-dcm-abl-audit.json
paper: Aero-servo simulations of an airborne wind energy system using geometry-resolved computational fluid dynamics | https://doi.org/10.5194/wes-10-2663-2025
kind: 反例
---

# Audit Pynaert et al. (2025, WES 10): Eqs. (11)/(12)/(28)-(30)/(A3) errors, live f_aero_CFDFW.py transposed update_dcm bug, asymmetric J, ABL UDF NaN & roughness mismatches

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9f5b1de5bf0b/original.json) 中的 `draft.artifact`。

> Forensic paper-, source-code-, and trajectory-data audit of Pynaert et al. (2025, Wind Energy Science 10, 2663-2684; pinned pyfsi/AWEsim commit 0a0b4baa; archived 600-point megawes_optimised_path_cfd.csv; CasADi F_aero.c/F_int.c; ANSYS Fluent ABL_koSST.c/set_simulation.jou/patches.jou; upstream awebox/megawes_data.py) establishing seven primary discrepancies alongside six verified passing controls and a cross-paper comparison with Uddin et al. (2024, Energies 17, 3602): (1) Startup transition Eqs. (29)-(30) (p.

## 依据

- [Aero-servo simulations of an airborne wind energy system using geometry-resolved computational fluid dynamics](https://doi.org/10.5194/wes-10-2663-2025)
- [原投稿 #743](https://github.com/Ephemeral6/OpenSciLang/pull/743) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/24797e92afa97ad5ceb4fece54d2ebcb14886363/contributions/fluid-7a7311f380b7/pynaert-2025-awesim-equations-dcm-abl-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
