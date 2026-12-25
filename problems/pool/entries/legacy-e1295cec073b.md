---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143143
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-c8070c7cd3dc/aridity-label-mismatch.json
paper: On the Sensitivity of Standardized-Precipitation-Evapotranspiration and Aridity Indexes Using Alternative Potential Evapotranspiration Models | https://doi.org/10.3390/hydrology10030064
kind: 反例
title_en: Reclassifying the same 18 aridity indices with mixed, UNESCO and UNEP thresholds gives five, four and seven label mismatches respectively. None reproduces all of Table 5.
---

# 用混合、UNESCO 和 UNEP 三套阈值重分同一组干燥指数，表 5 的 18 个标签分别有 5、4、7 个不符

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e1295cec073b/original.json) 中的 `draft.artifact`。

> critic 结论（kind=counterexample）：在 Tegos 等 2023（Hydrology 10(3):64，MDPI HTML 全文，agent 核对）中固定一条可复核预测——“Table 5 的气候区标签由 Table 3 阈值和同表 AI 值唯一决定”——改变一个条件（只换阈值方案：本文混合方案（参数法暂用 UNESCO） / 全 UNESCO / 全 UNEP）后，三种方案下分别有 5/18、4/18、7/18 个单元格标签与阈值不符，这三种方案均不能让 18 格全部自洽（例：Kettleman PM 的 AI=0.155 标为 Semi-arid，而 UNESCO 阈值 0.03–0.2 为 Arid；Gerber Thornthwaite 的 AI=0.762、Durham 0.695 在 UNEP 下 &gt;0.65 应为 Humid，却标 Sub-humid）。这是表格层面的反例，不推翻“PET 模型改变 AI 分类”的定性结论，但“PM 下 4 站半干旱、1 站干旱、1 站亚湿润”的计数依赖错标。另得四项接口问题：(1) 摘要的比值措辞可读作 PET/P，§2.2 公式为 AI=P/PET，Table 3 阈值只对 P/PET 有意义；将 PM 列逐项取倒数后，6 站全落入 Humid。

## 依据

- [On the Sensitivity of Standardized-Precipitation-Evapotranspiration and Aridity Indexes Using Alternative Potential Evapotranspiration Models](https://doi.org/10.3390/hydrology10030064)
- [原投稿 #216](https://github.com/Ephemeral6/OpenSciLang/pull/216) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/evap-c8070c7cd3dc/aridity-label-mismatch.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
