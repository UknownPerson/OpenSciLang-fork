---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-112654
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-241a90bc6d70/gauss-charge-pairing.json
paper: FDTD for Hydrodynamic Electron Fluid Maxwell Equations | https://doi.org/10.3390/photonics2020459
kind: 提案
title_en: On a periodic grid, using the same current preserves the Gauss residual across half steps in exact arithmetic. Filtering only one side produces drift in a 30-step test.
---

# 周期网格上使用同源电流时，精确运算保持跨半步的高斯残差

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5a0c37c5e919/original.json) 中的 `draft.artifact`。

> Zhao 与 Liu (2015) 式 (11)–(14) 的周期网格模型中，边平均后的 Yee 散度等于节点中心差分。电流同源时，精确算术保持跨半步的高斯残差，单侧滤波可能引入漂移。独立复算 30 步最大偏差为 20899/1680。介质例守恒的是加权散度，未证明完整求解器稳定。

## 依据

- [FDTD for Hydrodynamic Electron Fluid Maxwell Equations](https://doi.org/10.3390/photonics2020459)
- [原投稿 #118](https://github.com/Ephemeral6/OpenSciLang/pull/118) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-241a90bc6d70/gauss-charge-pairing.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
