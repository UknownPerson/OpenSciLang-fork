---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-112632
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-15f3952b1adb/sech-norm-budget.json
paper: Solitary wave solutions for the nonlinear Schrodinger equation with power law nonlinearity | https://doi.org/10.1088/1742-6596/3027/1/012028
kind: 提案
title_en: In one soliton test, rederiving β₂ with a changed sign on the γa term reduces the finite difference residual from 1.30 to about 3 × 10⁻¹¹.
---

# 一个孤子算例中，改变 γa 项的符号并重推 β₂ 后，有限差分残差从 1.30 降至约 3 × 10⁻¹¹

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-05ad608040cf/original.json) 中的 `draft.artifact`。

> 从 Kudaibergenov & Syzdykova (2025) 式 (25) 提取 k=1 实系数 sech 孤子作为最小模型：A²=−6νκ²/(3γ+2λ)，c=3a²ν−2aβ1+β3−νκ²，范数 N=−12νκ/(3γ+2λ)。有限差分实测发现：在正例 P1（aγ≠0）中按原文式 (10) 取 β2 得不到解（残差 1.30），本稿重推 β2=[−β1(3γ+2λ)+6aν(γ+λ)]/(3ν) 后残差 3e-11；按印刷式 (1) 推导，式 (7) 中 γa 的符号应为正，两种 β2 相差 2aγ。Fig.1–2 参数违反 (22)/(25) 的条件 6υ/(3γ+2λ)&lt;0；Fig.3–4 对应 (36)/(38)，符号条件满足；四张图图注 β2=0.5 与式 (10) 的 8/3、重推的 2/3 都不符。原文无势能和耗散项，故范数预算检验作为扩展：实势贡献为 0，线性耗散给 −2δN，β2 的虚部 η 给 −2η∫|q|⁴。Rattle/AnTT 仅为草案，未构建。

## 依据

- [Solitary wave solutions for the nonlinear Schrodinger equation with power law nonlinearity](https://doi.org/10.1088/1742-6596/3027/1/012028)
- [原投稿 #116](https://github.com/Ephemeral6/OpenSciLang/pull/116) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-15f3952b1adb/sech-norm-budget.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
