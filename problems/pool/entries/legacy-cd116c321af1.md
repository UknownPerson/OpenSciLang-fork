---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-144003
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/critical-quantization-and-dispersion.json
paper: R. Descartes · La Dioptrique | https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29
kind: 反例
---

# 临界角附近的量化与色散

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cd116c321af1/original.json) 中的 `draft.artifact`。

> The proved u8^4 Snell-Descartes kernel (kernel/snell) is exact on integer half-chords, but quantization and physical idealizations flip its transmission/TIR verdict near the critical angle. (1) Rounding real (n1, n2, R*sin(theta1)) into u8^4 produces both false TIR and false transmission across Descartes 3:2, crown glass (1.52 and SCHOTT N-BK7 1.5168), water (1.333), and diamond (2.419); for 3:2 glass-&gt;air, raising R from 100 to 255 widens the misclassification band (0.1280 deg false TIR -&gt; 0.1509 deg false transmission), and by an exact parity law no integer R ever zeros the error when n1 is odd.

## 依据

- [R. Descartes · La Dioptrique](https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29)
- [原投稿 #598](https://github.com/Ephemeral6/OpenSciLang/pull/598) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/critical-quantization-and-dispersion.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
