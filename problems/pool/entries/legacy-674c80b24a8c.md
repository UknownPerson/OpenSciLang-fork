---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-195925
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/bea053e2b7e15c0e2babb3823e93b80d6edc73ed/contributions/voltage-model/circuit-to-element-counterexamples.json
paper: G. S. Ohm · The Galvanic Circuit | https://en.wikisource.org/wiki/Page:Scientific_Memoirs,_Vol._2_%281841%29.djvu/490
kind: 反例
---

# Five-regime counterexample audit of Ohm's S=A/L -&gt; V=IR bridge and kernel voltage contract

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-674c80b24a8c/original.json) 中的 `draft.artifact`。

> Five-regime quantitative counterexample audit of the modeling bridge from Ohm's whole-circuit law S = A/L (1827 Die galvanische Kette; 1841 Scientific Memoirs Vol. II, p. 478) to single-element V = I*R and OpenSciLang's kernel/src/lib.rt voltage(i: u8, r: u16) -&gt; u32 at HEAD dea53ea7 (first kind: "counterexample" record for Issue #3 voltage-model, strictly non-duplicating divider-order.json, local-drop.json, local-law.json, and voltage-attack). (1) Ohm's own air-leakage PDE u'' = beta^2 u (§§11, 15, 22, 29; catching a reversed-meaning 1841 translation erratum on p. 487 where German p.

## 依据

- [G. S. Ohm · The Galvanic Circuit](https://en.wikisource.org/wiki/Page:Scientific_Memoirs,_Vol._2_%281841%29.djvu/490)
- [原投稿 #704](https://github.com/Ephemeral6/OpenSciLang/pull/704) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/bea053e2b7e15c0e2babb3823e93b80d6edc73ed/contributions/voltage-model/circuit-to-element-counterexamples.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
