---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-165127
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-e764a00f9f6d/temporal-fields-audit.json
paper: Maximizing the symmetry of Maxwell’s equations | https://doi.org/10.3389/fphy.2024.1388397
kind: 反例
title_en: If two expressions describe the same wave speed in a medium, they agree only at refractive index √2. For index 3/2, the squared speed ratios are 4/9 and 5/9.
---

# 若两式描述同一介质波速，仅在折射率为 √2 时相容

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-6bc6b683131e/original.json) 中的 `draft.artifact`。

> 核对 Reggia (Front. Phys. 12:1388397, 2024) 出版版全文 15 页 PDF（CC BY 4.0），严格区分三维时间位置矢量 𝐭（∇_𝐭）与一维时钟时间 t（∂_t），核查四组内部一致性及条件性反例（投稿者用原版纯标准库 Fraction 脚本核查样例并另用 SymPy 独立复核；SI 量纲核查同时确认 Eqs. 2.11b/2.13b/5.2/5.3 本身量纲自洽）：(1) §5.2 均匀无源介质（n &gt; 1）中，Eq. (5.8) 的 v_t = c/n &lt; c 若与 Eq. (3.13) 的表观速率同义，将与 v_t ≡ c 矛盾，p. 12 又将 v_t = c/n 改为固有时速率 v_τ = c/n 代入 Eq. (3.17) 得 Eq. (5.10) v_x = c√(1−1/n²)，与同页 Eq. (5.6a)/(5.8) 的 v_x = c/n 若均指介质中 r-space 波的传播速度，则在除 n = √2 外的一切介质（含全部有理折射率 n = p/q &gt; 1）冲突（玻璃 n = 3/2 时 (v_x/c)² 为 4/9 对 5/9，差 1/9）；且 Eqs. (5.4)–(5.7) 中 (E_x, B_x) 与 (E_t, B_t) 严格解耦，纯 𝐭-space 介质波（E_x = B_x ≡ 0）逐分量满足全部方程而无任何向 r-space 的“溢出”机制。(2) §2.2 对偶变换 Eq. (2.8) 只要 ρ ≠ 0 或 J ≠ 0 即越出 p.

## 依据

- [Maximizing the symmetry of Maxwell’s equations](https://doi.org/10.3389/fphy.2024.1388397)
- [原投稿 #292](https://github.com/Ephemeral6/OpenSciLang/pull/292) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-e764a00f9f6d/temporal-fields-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
