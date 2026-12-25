---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090224
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-80d07db4aaf1/gao-cfl-phase.json
paper: Existence and Uniqueness Theorem for Uncertain Wave Equation | https://doi.org/10.3390/sym14020191
kind: 提案
title_en: An independent wave scheme shows roughly fourfold frequency error reduction when grid resolution doubles. A counterexample to one estimate in equation (24) does not disprove existence or uniqueness.
---

# 另设显式三点波动格式可得 CFL 必要条件

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-20c01e9c2f1d/original.json) 中的 `draft.artifact`。

> Gao 2022 讨论不确定波动方程的适定性。本文另设周期域、平移不变的显式三点格式，给出正波速与正步长下的 CFL 必要条件。对例 2 的 k=1 驻波，网格加密一倍使频率误差约缩小四倍。另给出式 (24) 末项估计的反例，未据此否定存在唯一性。形式化草案尚未构建。

## 依据

- [Existence and Uniqueness Theorem for Uncertain Wave Equation](https://doi.org/10.3390/sym14020191)
- [原投稿 #74](https://github.com/Ephemeral6/OpenSciLang/pull/74) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-80d07db4aaf1/gao-cfl-phase.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
