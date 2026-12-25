---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-154110
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/fluid-0f05a069438c/stft-window-budget.json
paper: Spatiotemporal spectral transfers in fluid dynamics | https://doi.org/10.1103/physrevfluids.10.064602
kind: 提案
title_en: In a doubly periodic flow model, the dissipation inferred from equations (6) and (25) differs from printed equation (47) by a factor of two and reverses sign for m = 1.
---

# 双周期流动模型中，式（6）和（25）推得的耗散项与印刷式（47）相差两倍，m = 1 时符号也相反，原因待核

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-72a84cdb18cd/original.json) 中的 `draft.artifact`。

> 草稿+测试。原文（Mondal 等 2025，PRFluids 10, 064602）的核心量化关系是 STFT 时频预算式 (22)–(25)：½∂_τ|ĝ(k,ω,τ)|² = Σ_n Re[ĝ* Â_n]。任务探针要的入口/出口/壁面在原文中不存在：数值模型是双周期方盒（第 19 页式 (76)），预算只有强迫 F（可正可负）、耗散 D（汇）、非线性平流 N（再分配）。替代检验：把 STFT 窗口当作时间控制体，矩形窗 α=0 时 ∂_τĝ 恰为窗口前沿样本减后沿样本的相位加权差。最小模型取单模态 du/dt = F0 cos Ωt − ν0 u − ν1 k² u，给出量纲、定义域、零阻尼恒力极限的有理正例（τ=3 s、T=2 s 时 ∂_τE = Re[ĝ*f̂] = 12 m²/s）和应拒绝输入。原作者的矩形与 Tukey 窗测试中，式 (22) 与式 (24) 的残差最大显示值分别为 7.3e-12 m/s 与 3.4e-12 m²/s；2D 周期盒中 Σ_{k,ω}N 相对 max|N| 约 1e-15。另发现式 (47) 按印刷形式 −Σν_m(−k²)^m E 与式 (6)(25) 推得的 −2Σν_m k^{2m} E 不一致（m=0 差 2 倍，m=1 符号相反且差 2 倍），疑似排印问题，尚未经人工复核。Rattle/AnTT 草案未构建、未证明（待跑）。

## 依据

- [Spatiotemporal spectral transfers in fluid dynamics](https://doi.org/10.1103/physrevfluids.10.064602)
- [原投稿 #258](https://github.com/Ephemeral6/OpenSciLang/pull/258) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/fluid-0f05a069438c/stft-window-budget.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
