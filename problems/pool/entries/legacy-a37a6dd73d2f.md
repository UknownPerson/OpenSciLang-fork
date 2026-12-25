---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-185515
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/hooke-source/rattle-hooke-kernel.json
paper: R. Hooke · Lectures de Potentia Restitutiva | https://archive.org/details/bim_early-english-books-1641-1700_lectures-de-potentia-res_hooke-robert_1678/page/n2/mode/1up
kind: 提案
---

# 胡克弹性定律的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a37a6dd73d2f/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/hooke/ 中完成胡克弹性定律 Ut tensio, sic vis（Hooke 1678, Lectures de Potentia Restitutiva, pp. [1]–[4]）结合现代弹性比例极限（OpenStax §12.4）、线性叠加、弹性势能 U = (1/2)kx² 与零点去皮约定（Featured #18, hooke-source）的 Rattle/AnTT 零公理形式化、实机编译验证与六组语义负对照。规格 specs/Lib.antt 在 native.Rat (ℚ) 中以防作弊方式直接写出弹性极限内的比例规格 HookeProportionalRat（0 &lt; x1, x2 ≤ x_yield × ((f1 // x1) ≡ (f2 // x2))，不预先抄写交叉积 f1·x2 = f2·x1）、弹性势能规格 ElasticEnergyRat（nat u ≡ (1 // 2) *ℚ nat (k·x²)，不预先抄写 2·u = k·x²）与零点扣除规格 HookeAboveZeroBaselineRat；proofs/Lib.antt 在零公理下证明有理—自然数等价、超比例极限 x &gt; x_yield 显式拒斥、零伸长与零力空真排除、弹性限内线性叠加 F(x1+x2)=F(x1)+F(x2)、对称性与三载荷传递性、严格单调（x1 &lt; x2 ↔ f1 &lt;

## 依据

- [R. Hooke · Lectures de Potentia Restitutiva](https://archive.org/details/bim_early-english-books-1641-1700_lectures-de-potentia-res_hooke-robert_1678/page/n2/mode/1up)
- [原投稿 #346](https://github.com/Ephemeral6/OpenSciLang/pull/346) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/hooke-source/rattle-hooke-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
