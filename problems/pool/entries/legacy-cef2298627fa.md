---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-134737
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-9a1cd4ae89b1/boundary-flux.json
paper: Discrete Symmetry Group Approach for Numerical Solution of the Heat Equation | https://doi.org/10.3390/sym12030359
kind: 提案
title_en: One Crank–Nicolson step raises normalized rod heat by 1/4 with prescribed end temperatures. Zero end flux preserves heat, though a three-point arithmetic mean falsely reports a 1/24 loss.
---

# 同一根杆做一步 Crank–Nicolson 更新，指定端温时归一化热量增加 1/4，端点零通量时守恒

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cef2298627fa/original.json) 中的 `draft.artifact`。

> 侧面绝热、体热源为零，杆的总热量仍可由端点改变。同一初态走一步经典 CN，指定端温时归一化热量增加 1/4，镜像零通量时不变。后者若用三点算术平均，会误报减少 1/24。

## 依据

- [Discrete Symmetry Group Approach for Numerical Solution of the Heat Equation](https://doi.org/10.3390/sym12030359)
- [原投稿 #194](https://github.com/Ephemeral6/OpenSciLang/pull/194) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/heat-9a1cd4ae89b1/boundary-flux.json)。原作者列出的 1 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
