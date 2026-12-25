---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-172244
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sparc-rar-1/cusp-likelihood-and-table-b1-slope-audit.json
paper: Radial acceleration · y = θ₀·(｜θ₁ + x｜^θ₂ + x) | https://arxiv.org/pdf/2301.04368v2#page=8
kind: 反例
---

# 核对星系加速度模型与表 B1 斜率

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b5a4c949b387/original.json) 中的 `draft.artifact`。

> Independent audit of SPARC-RAR rank 1, Desmond, Bartlett & Ferreira, arXiv:2301.04368v2, Tables 1 and B1. The unconditional low-acceleration slope fails: (1,0,1/2) gives y=sqrt(x)+x and limiting slopes 1/2 and 1. The stated high-acceleration limit is valid for positive normalization. At the rounded printed fit (0.84,−0.02,0.38), the derivative diverges at x=0.02 inside the stated range. In synthetic Eq. (2)–(3) tests with 0.25 natural-log errors the Taylor log likelihood differs from numerical marginalization by −3.02 to −4.89 nats at x=0.0199 and 0.01999, y=0.155, and +7.38 nats at x=0.019, y=0.50.

## 依据

- [Radial acceleration · y = θ₀·(｜θ₁ + x｜^θ₂ + x)](https://arxiv.org/pdf/2301.04368v2#page=8)
- [原投稿 #311](https://github.com/Ephemeral6/OpenSciLang/pull/311) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sparc-rar-1/cusp-likelihood-and-table-b1-slope-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
