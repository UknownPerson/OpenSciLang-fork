---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-184031
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kirchhoff-source/rattle-kirchhoff-kernel.json
paper: G. Kirchhoff · Ueber den Durchgang eines elektrischen Stromes durch eine Ebene | https://zenodo.org/records/2422851
kind: 提案
---

# 基尔霍夫电路定律的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c553fa3de69c/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/kirchhoff/ 中完成基尔霍夫电路两条定律（KCL/KVL）与惠斯通电桥平衡定理 ω1/ω2 = ω3/ω4（Kirchhoff 1845, Annalen der Physik und Chemie Bd. 64, pp. 513–514 & Taf. V Fig. 4；Featured #21, kirchhoff-source）的 Rattle/AnTT 零公理形式化、实机编译验证与五组语义负对照。规格 specs/Lib.antt 在有符号整数 ℤ 中按原文 Taf. V Fig. 4 固定箭头定义四节点 KCL 与双内回路/外回路/电池回路 KVL（两内回路均沿 C→D 取 +I5·ω5，消除失衡电桥 −30/3203 V 的历史误号陷阱），并在 native.Rat (ℚ) 中以防作弊方式直接写出有理比例平衡规格 BridgeBalancedRat（(w1 // w2) ≡ (w3 // w4)，不预先抄写清分母交叉积 w1·w4 = w2·w3）与转置比例 BridgeTransposeRat；proofs/Lib.antt 在零公理下证明 ℤ→native.Int 环序同构、基尔霍夫秩 (n−1) 节点冗余定理（三节点 C/D/A 推出节点 B）、内外回路抵消与基尔霍夫 p.

## 依据

- [G. Kirchhoff · Ueber den Durchgang eines elektrischen Stromes durch eine Ebene](https://zenodo.org/records/2422851)
- [原投稿 #340](https://github.com/Ephemeral6/OpenSciLang/pull/340) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kirchhoff-source/rattle-kirchhoff-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
