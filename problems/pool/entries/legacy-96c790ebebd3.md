---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-145933
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-fbc828604bd3/no-power-geometry-check.json
paper: Manufacturing of Advanced Composite Wind Turbine Blades for Counter Rotating Vertical Wind Turbine | https://doi.org/10.37358/mp.20.2.5350
kind: 未得到结论
title_en: The wind tunnel study reports rotational speed without power measurements. Treating printed solidity and chord lengths as exact gives radii of 0.42 and 0.386 m. Rounding permits a shared radius.
---

# 由实度和弦长反推两组风洞试验的叶片半径

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-96c790ebebd3/original.json) 中的 `draft.artifact`。

> 题目要求的“额定功率前后适用域与风速平均窗口”在本文中无据可依：未报告实测功率、额定点、负载控制或平均窗口，唯一的运行数据是图 14 风洞中两类叶片转速随风速的四点曲线。改为提取两个可复算的几何关系：若把表 1 印值当作精确数，实度与弦长比不相容于同一半径（10/7 对 14/9），按 σ=Nc/R 推得 R1=0.42 m、R2≈0.3857 m；NACA 0021 在 45 mm 弦长下的型线周长算得约 94.4 mm，与第 49 页“94 mm”相符。考虑表格舍入则同半径也可能成立。另给出风洞点的拒绝条件。对读的 DTU V52 激光雷达论文有额定点和 10/15 分钟平均，与本文变量不兼容，只能共用转速单位换算。

## 依据

- [Manufacturing of Advanced Composite Wind Turbine Blades for Counter Rotating Vertical Wind Turbine](https://doi.org/10.37358/mp.20.2.5350)
- [原投稿 #232](https://github.com/Ephemeral6/OpenSciLang/pull/232) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbine-fbc828604bd3/no-power-geometry-check.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
