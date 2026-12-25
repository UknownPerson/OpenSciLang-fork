---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-041221
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/spring-compose/rattle-spring-kernel.json
paper: R. Hooke · Lectures de Potentia Restitutiva | https://archive.org/details/bim_early-english-books-1641-1700_lectures-de-potentia-res_hooke-robert_1678/page/n2/mode/1up
kind: 提案
---

# 弹簧串联模型的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7bbeb94b8e72/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/spring/ 中完成胡克理想线性弹簧串联与并联组合（Hooke 1678, Lectures de Potentia Restitutiva, pp. [1]–[4]；OpenStax College Physics 2e §16.1 式 16.1；Featured #19, spring-compose）的 Rattle/AnTT 零公理形式化、实机编译验证与六组语义负对照，与既有 kernel/hooke/（#18 单簧定律与比例极限）互补，并在既有 kernel/parallel/（#19/#20 u8 串联弹簧调和刚度、刚度见证与 AM-HM 刚度界）基础上零改动地扩展至全 u16 劲度、严格零劲度拒斥、u8 柔度相加与精确 1000/k 换算、并联弹簧、串并联伸长与分载、静力弹性势能守恒及无质量刚杆力学。规格 specs/Lib.antt 包含 7 个 unfoldable 谓词（其中 6 条直接在 native.Rat (ℚ) 中写出未化简物理契约：ExactComplianceMmPerN、含 0 &lt; num 的 SeriesStiffnessRat、SeriesStretchRat、ParallelStretchRat、ParallelLoadShareRat、RigidBarPureTranslationRat，以及直接陈述 k_eq = k1 + k2 的 ParallelStiffnessSpec）；

## 依据

- [R. Hooke · Lectures de Potentia Restitutiva](https://archive.org/details/bim_early-english-books-1641-1700_lectures-de-potentia-res_hooke-robert_1678/page/n2/mode/1up)
- [原投稿 #448](https://github.com/Ephemeral6/OpenSciLang/pull/448) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/spring-compose/rattle-spring-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
