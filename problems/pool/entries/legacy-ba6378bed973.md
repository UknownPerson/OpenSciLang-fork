---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-074447
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-a30c518f6b84/conventional-soe-sign.json
paper: Determination of Lithium-Ion Battery Capacity for Practical Applications | https://doi.org/10.3390/batteries9090459
kind: 反例
---

# 式 (15) 能否还原表 4 中常规方案的期末储能状态

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ba6378bed973/original.json) 中的 `draft.artifact`。

> Bašić 等表 4 的 Conventional 期末 SOE 能否由式 (15) 算出？以 η=1 的 Nominal 行反推同一循环的端口净电能 ΔE=E_ch−E_dis，得 0.960、0.708 Wh。刊印值恰等于 η·ΔE/E_av,Conv（9.054%、6.380%），相当于放电项乘以 η，而式 (15) 规定除以 η。按式 (15)，期末 SOE 为正需 E_ch&lt;7.1 Wh，低于表 2 全部容量，所以应为负。再按 Proposed 行反推能量，式 (15) 约给 −5.0%、−3.9%。Proposed 仍最准，但基线误差的大小和符号需作者用原始数据核对。

## 依据

- [Determination of Lithium-Ion Battery Capacity for Practical Applications](https://doi.org/10.3390/batteries9090459)
- [原投稿 #569](https://github.com/Ephemeral6/OpenSciLang/pull/569) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-a30c518f6b84/conventional-soe-sign.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
