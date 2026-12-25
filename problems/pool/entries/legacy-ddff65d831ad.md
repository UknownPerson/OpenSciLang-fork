---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-172256
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/lensing-a7aa97c73eec/rd-lensing-stencil-and-metric-audit.json
paper: Chemistry does general relativity: reaction-diffusion waves can model gravitational lensing | https://doi.org/10.3389/fphy.2023.1315966
kind: 反例
title_en: With unit grid spacing, the printed nine-point Laplacian returns 96 for a quadratic field whose exact Laplacian is 16. Missing normalization explains the sixfold discrepancy. Implementation remains unknown.
---

# 网格步长为 1 时，二次场的拉普拉斯算子真值为 16，印刷的九点格式算得 96

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ddff65d831ad/original.json) 中的 `draft.artifact`。

> 核对 Cohen-Cobos 等 (Front. Phys. 11:1315966, 2024，CC BY 4.0 出版版 PDF 10 页，高分辨率目视检查 Figs. 1–8)，以纯标准库精确有理/数值脚本（-O 安全 check()）并另用 SymPy 独立复核，核对印刷公式、单位及弱场外推边界：(1) p. 4 Eq. (3) 球冠弧长误将接触角分母 R 印作 h（arcsin[(R−h)/h]），使论文自身实验范围（h=2 mm, R∈[3,13] mm）中所有 R &gt; 4 mm 障碍物（含 Fig. 5 的 R=6, 12 mm）均越出实 arcsin 定义域，Fig. 7 的 R=4 mm 给出 d_c = 0（真值 8π/3 ≈ 8.377580 mm），R=3 mm 偏低 14.9%。(2) p. 6 Eq. (8) 常扩散系数下的九点拉普拉斯格式遗漏 1/(6 Δx²) 归一化因子（即使取 Eq. 9 的 Δx = 1 仍精确偏大 6 倍：二次场 u=3x²+5y²+7xy 真值 16，印式 96），将显式欧拉 CFL 界收紧 6 倍（正确归一化九点 L² 界 r ≤ 3/8、L^∞ 凸组合界 r ≤ 3/10，印式仅 L² r ≤ 1/16）并按 Luther 标度使有效扩散放大 6 倍、波速放大 √6 倍（若作者未公开源码未另行吸收 1/6）。(3) pp. 7–8 Eqs. (13)–(16) 与 Fig. 8B：Eq. (12) 给出欧氏空间线元。原文明示 Eq. (16) 仅用至弱场一阶。

## 依据

- [Chemistry does general relativity: reaction-diffusion waves can model gravitational lensing](https://doi.org/10.3389/fphy.2023.1315966)
- [原投稿 #324](https://github.com/Ephemeral6/OpenSciLang/pull/324) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/lensing-a7aa97c73eec/rd-lensing-stencil-and-metric-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
