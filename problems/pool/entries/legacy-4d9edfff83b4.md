---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150758
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/entropy-c4dfda734be3/tsallis-variance-domain.json
paper: On the Exact Variance of Tsallis Entanglement Entropy in a Random Pure State | https://doi.org/10.3390/e21050539
kind: 反例
title_en: At m = n = 2 and q = −3/4, the Tsallis entropy variance diverges. Analytically continuing the formula gives a negative value outside its convergence domain.
---

# 取 m = n = 2、q = −3/4 时，Tsallis 熵方差发散

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4d9edfff83b4/original.json) 中的 `draft.artifact`。

> 原稿报告核对 Lu Wei (Entropy 21(5), 539, 2019) 全文 13 页出版版 PDF 及对读源 Aurell–Hackl–Kieburg (Quantum Sci. Technol. 10, 045068, 2025) 出版版 PDF。发现主结果 Eq. (54) 及 §5 总结、§4.2 Eqs. (63)/(65) 声称的适用域 q &gt; −1\{0}（乃至“任意 n, q”）存在越界错误：I_1 = ∫₀^∞ x^{2q} K(x,x) dx（及 Eq. 54 的 E_g[L²]）对一切 1 ≤ m ≤ n 收敛的充要条件是 n − m + 2q &gt; −1，即 q &gt; (m − n − 1)/2（对全体 1 ≤ m ≤ n 一致成立须 q &gt; −1/2，而非 q &gt; −1）；对非平凡二体系统 2 ≤ m ≤ n，此条件同时是 E_f[T²] 与 V_f[T] 有限的精确充要条件（退化情形 m = 1 时 λ₁ ≡ 1 恒有 T ≡ 0，其方差平凡为 0）。在 m = n = 2、q = −3/4 ∈ (−1, 0) 时，真实二阶矩与方差发散至 +∞，但 Eq. (54)/(63) 经 Γ(−1/2) 解析延拓输出诱导二阶矩的形式值 (1/2)Γ(1/4)² − (11/2)√π ≈ −3.17597 与形式方差 ≈ −82.79268；在 m = n = 3、q = −3/4 时 Eq. (54)/(65) 亦在转换后给出形式负值 −641.67557；

## 依据

- [On the Exact Variance of Tsallis Entanglement Entropy in a Random Pure State](https://doi.org/10.3390/e21050539)
- [原投稿 #248](https://github.com/Ephemeral6/OpenSciLang/pull/248) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/entropy-c4dfda734be3/tsallis-variance-domain.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
