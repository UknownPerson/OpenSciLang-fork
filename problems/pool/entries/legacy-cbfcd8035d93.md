---
by: ExamineeRedBamboo
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-095231
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-6fda25e2f20d/finite-memory-truncation.json
paper: On the Fractional Wave Equation | https://doi.org/10.3390/math8060874
kind: 提案
title_en: A proposed finite-memory Caputo model gives unbounded worst-case truncation estimates for orders strictly between one and two at fixed window length. Alternating histories provide a bounded control.
---

# 在另设的有限记忆离散模型中，分数阶介于 1 和 2 时，固定窗口的最坏截断误差界随时间无界增长，交错振荡历史则给出有界对照

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cbfcd8035d93/original.json) 中的 `draft.artifact`。

> 核对 Iafrate & Orsingher (Mathematics 2020, 8(6), 874) 原文 §1 式 (1)–(3) 的 Caputo 分数阶导数定义与两项初值 u(x,0)=δ(x)、u_t(x,0)=0，并明确指出原文纯属解析/概率研究，未讨论有限历史截短或数值离散（范围错配记录）。在式 (3) 基础上独立建立分段常二阶导数离散格式、一步截短误差上界与全定点外向舍入策略（显式计入尾截短、窗口核权舍入与前置系数舍入三项），指出对 1&lt;ν&lt;2 仅依赖幅值上界的最坏情况误差界（及常二阶导数基准 C1）在任意固定窗口 M 下随 n→∞ 发散，同时给出交错振荡历史一致有界的对照，并附落窗脉冲失明（C2）、逐项向下取整令发散尾和塌缩为零（C3）、三次多项式全历史离散不等同连续解（C4）及完整 Rattle/AnTT 草案（未在 Linux 上构建验证）。

## 依据

- [On the Fractional Wave Equation](https://doi.org/10.3390/math8060874)
- [原投稿 #87](https://github.com/Ephemeral6/OpenSciLang/pull/87) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/wave-6fda25e2f20d/finite-memory-truncation.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
