---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133000
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/blackhole-90ca75ace4d7/transition-prob-units.json
paper: Transition between Schwarzschild black hole and string black hole | https://doi.org/10.1103/mxdb-2j39
kind: 反例
title_en: Inserting an inverse length directly into the exponential in equation (3.38) makes the result depend on units. Multiplying by a reference length yields a dimensionless exponent.
---

# 将长度倒数直接代入式 (3.38) 的指数会使结果依赖长度单位

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-babadd8a25fd/original.json) 中的 `draft.artifact`。

> 出版版 PRD 112, 026031 中 (3.16) 令 k ≡ λ = n/(2r0)（量纲为长度倒数），若未指定隐含参考长度就把 λ 的数值代入 (3.38) P = exp(−2kπ)，所得数值随长度单位改变；arXiv v2 原有的归一化长度 c = 8πG2∫dρ 在出版版中被删去。本稿给出无量纲契约 k = λℓ = n·ell/(2r0)、z = 2(λℓ)e^(−Φ)、P = exp(−π n ell/r0)，用标准库脚本复核 (2.14)/(2.18)/(3.16)/(3.17)，并对 (3.27) 数值积分验证反射比趋于 exp(−2πk)；与 Matsuo (2023) 对读后，两文的 β、Φ 定义和 string/transition 含义都不兼容，不能复用同一契约。

## 依据

- [Transition between Schwarzschild black hole and string black hole](https://doi.org/10.1103/mxdb-2j39)
- [原投稿 #181](https://github.com/Ephemeral6/OpenSciLang/pull/181) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/blackhole-90ca75ace4d7/transition-prob-units.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
