---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-232154
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/62a0bedef96cae0656daaa0b19d09bbfa41a1271/contributions/sea-1508f6b838f6/frisia-v1-randomization-frida-equations-vlm-audit.json
paper: Feedback-based sea level rise impact modelling for integrated assessment models with FRISIAv1.0 | https://doi.org/10.5194/gmd-18-10017-2025
kind: 反例
---

# Audit of Ramme et al. (2025) FRISIAv1.0 & FRIDAv2.1: no-op SLR randomization, 24x productivity inversion, Eq. 5-18 & Table B2 errors, omitted VLM

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b3f1d256ff41/original.json) 中的 `draft.artifact`。

> Forensic audit of Ramme et al. (GMD 2025, 18, 10017-10052; FRISIAv1.0) against archived FRISIA v1.0.1/v1.1 (Zenodo 17882697/19795159), replication notebooks (Zenodo 15249065), and coupled FRIDAv2.1 XMILE modules. Passing controls confirm Sect. 6 notebook-to-text percentiles, Table B2 non-H_bar columns, and Fig. 1 manual calibration. Five primary defects are proven: (C1) SLRModel.py:195-198 rebinds a local loop variable so randomize=True leaves all 5 SLR scale factors pinned at 0.5 in ms_Paper_analyis_aggregation_level.ipynb (Figs. 4-7 & B9), omitting 38.6%-54.2% of 2100 GMSL variance, while dt is never applied in rate updates;

## 依据

- [Feedback-based sea level rise impact modelling for integrated assessment models with FRISIAv1.0](https://doi.org/10.5194/gmd-18-10017-2025)
- [原投稿 #735](https://github.com/Ephemeral6/OpenSciLang/pull/735) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/62a0bedef96cae0656daaa0b19d09bbfa41a1271/contributions/sea-1508f6b838f6/frisia-v1-randomization-frida-equations-vlm-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：从 351.0 到 571.5 mm，按原值计算增幅约 62.8%，按修正值计算低估约 38.6%。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
