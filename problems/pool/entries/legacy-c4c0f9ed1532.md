---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-060606
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/rounding-can-decide-the-verdict.json
paper: J. Kepler · Harmonices Mundi | https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up
kind: 反例
---

# 舍入何时改变开普勒定律的检验结论

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c4c0f9ed1532/original.json) 中的 `draft.artifact`。

> Rounding to the kernel's integer box can decide a kepler_within_tolerance verdict. Of its 18 passing benchmark pairs, only 3 pass for every real orbit that rounds to the same integers. With JPL elements, 9 of 28 planet pairs are rejected after rounding, although all agree within 0.13%. In the finest units, rounding alone first rejects an exactly Keplerian pair just above an axis ratio of 3.766. 内核的整数契约没有错，但舍入足以左右结论：18 组基准中仅 3 组不受舍入影响，28 对行星中有 9 对被误拒。

## 依据

- [J. Kepler · Harmonices Mundi](https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up)
- [原投稿 #563](https://github.com/Ephemeral6/OpenSciLang/pull/563) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/rounding-can-decide-the-verdict.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
