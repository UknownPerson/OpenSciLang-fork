---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-165411
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cloud-435574e8ec38/cre-sign-rcre-ambiguity.json
paper: Influence of cloud retrieval errors due to three-dimensional radiative effects on calculations of broadband shortwave cloud radiative effect | https://doi.org/10.5194/acp-24-3093-2024
kind: 提案
title_en: A relative radiative effect above 100% in the absorption channel implies opposite 1D and 3D signs. Reversing both signs leaves this ratio unchanged.
---

# 两种云辐射效应同时换号，相对效应不变

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-18db22f28ccb/original.json) 中的 `draft.artifact`。

> agent 读取 ACP 24, 3093–3114 (2024) 出版版全文后核对，尚未经人工复核。本文只算宽带短波，无长波计算；长波只出现在引言引用的 Stocker et al. 2013 TOA CRE（SW −50、LW +30、净 −20 W m−2）。p. 3093 的 cool/warm 句与 −50/+30 并列，只说明这组引用值采用增温为正，不能推出本文 CRE 的取号。本文没有写 CRE 公式和晴空通量。(1) Eq. (1) 的 rCRE = (1 − CRE1D/CRE3D)×100 在 CRE3D 非零时对整体换号和逐分量同步换号都不变，所以仅凭 rCRE 数据（Fig. 9、Fig. A2，Table 3 仅列通量）无法确定 CRE 正方向，净向下为正与以冷却为正两种带号口径都相容。(2) 若 CRE 按非负量级报告且分母非零，则 rCRE ≤ 100%；27 June 低太阳 abs 的 rCRE 超过 100%（Fig. 9c 约 585%/540%，Fig. A2c 约 355%/240%，目视读数），比值 CRE1D/CRE3D 约 −4.85/−4.40/−2.55/−1.40，说明 abs 是带号计算的，且 1D 与 3D 异号。这只排除"三个分量统一按量级报告"，不能区分各种带号约定。(3) p. 3099 以 "According to this definition" 把 rCRE &gt; 0 定义为 underestimate；低太阳 ↑、↓ 的 rCRE &gt; 0（Fig.

## 依据

- [Influence of cloud retrieval errors due to three-dimensional radiative effects on calculations of broadband shortwave cloud radiative effect](https://doi.org/10.5194/acp-24-3093-2024)
- [原投稿 #284](https://github.com/Ephemeral6/OpenSciLang/pull/284) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cloud-435574e8ec38/cre-sign-rcre-ambiguity.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
