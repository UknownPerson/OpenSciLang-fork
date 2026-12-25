---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-174434
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/newton-source/rattle-parallelogram-kernel.json
paper: I. Newton · Principia | https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_%281729%29/Axioms,_or_Laws_of_Motion
kind: 提案
---

# 牛顿推论一的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-fe8e5f3f3f5b/original.json) 中的 `draft.artifact`。

> 在隔离包 kernel/newton/ 中实现了牛顿《原理》推论一（位移/冲量平行四边形）的零公理有符号二维向量 Rattle/AnTT 内核（openscilang_newton，proved = True），并在真实自举编译器 anthropics/rattle@3237c149 上完成正例构建与 5 组语义负对照验证。规格在 RattleIntegers.Integer.ℤ 中直接以分量合成定义 resultant_norm_sq（不预展开 2*(v·w)），proofs/Lib.antt 机械证明拉丁本 ABDC 顶点移位 D-A=(B-A)+(C-A)、精确余弦平方展开、平行四边形恒等式、毕达哥拉斯正交充要条件、拉格朗日恒等式、非共线严格柯西–施瓦茨与标量相加严格高估定理（含 (3,0)+(0,4) 得 25 &lt; 49 见证）、以及初速漂移充要条件；7 个全区间 i16-&gt;i64 #[total] 函数以退出码 0 通过，5 个语义变异体全部在 RattleTheorem 各自唯一目标上被拒（退出码 1，套件返回 2 = review_required）。

## 依据

- [I. Newton · Principia](https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_%281729%29/Axioms,_or_Laws_of_Motion)
- [原投稿 #312](https://github.com/Ephemeral6/OpenSciLang/pull/312) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/newton-source/rattle-parallelogram-kernel.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
