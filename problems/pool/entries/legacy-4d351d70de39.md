---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130159
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/thermoelectric-7011d349707d/table1-unit-trace.json
paper: Comprehensive Review on Thermoelectric Electrodeposits: Enhancing Thermoelectric Performance Through Nanoengineering | https://doi.org/10.3389/fchem.2021.762896
kind: 提案
title_en: After unit conversion, 25 of 30 complete thermoelectric rows reproduce the reported power factor within 2.2%. The two Abad rows reverse the pairing given in the text.
---

# 统一单位后，30 个可解析完整行中有 25 行的热电功率因子复算偏差在 2.2% 以内

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4d351d70de39/original.json) 中的 `draft.artifact`。

> 定位 Wu et al. 2021（Front. Chem. 9:762896）式 (1)(2) 与 Table 1 的单位：式 (1) 用 V/K、S/m、W/(m·K)、K，Table 1 用 µV/K、S/cm、W/(m·K)、µW/(m·K²)，换算因子 10⁻⁴ 经精确有理数核对，按 |PF报/PF算−1|≤0.022 在舍入前检验，30 个可解析完整行中 25 行通过。把 Manzano 的异常符号按 |S|=58 修复则为 26/31。Abad 两行的 PF 与正文配对相反，ZT 是否同样错配仍需独立证据。温度列多用 RT，式 (2) 未指定 ZT 对应温度。

## 依据

- [Comprehensive Review on Thermoelectric Electrodeposits: Enhancing Thermoelectric Performance Through Nanoengineering](https://doi.org/10.3389/fchem.2021.762896)
- [原投稿 #173](https://github.com/Ephemeral6/OpenSciLang/pull/173) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/thermoelectric-7011d349707d/table1-unit-trace.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
