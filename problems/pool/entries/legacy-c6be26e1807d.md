---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-180257
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-508c6f871c9f/expanding-gravitation-consistency-audit.json
paper: Dark matter and dark energy denote the gravitation of the expanding universe | https://doi.org/10.3389/fphy.2022.995977
kind: 反例
title_en: With positive constant background acceleration a, equation (24) gives a rotation speed growing as √(ar) at large radius. This rules out a flat outer curve under that additive model.
---

# 若背景加速度 a 为正的常量，式 (24) 的旋转速度在远处随 √(ar) 增长

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c6be26e1807d/original.json) 中的 `draft.artifact`。

> 核对 Annila & Wikström (Front. Phys. 10:995977, 2022，CC BY 4.0 出版版 PDF 15 页，高分辨率目视检查 pp. 1–12 全部公式 Eqs. 1–27 与 Figs. 1–7)，以纯标准库精确有理/数值脚本（-O 安全 check()）并另用 SymPy 独立复核，区分四组内部代数、量纲和符号问题与条件性模型对照：(1) p. 9 Eq. (24) 线性叠加旋转曲线 v²/r = a + a_o 恒满足精确多项式恒等式 v⁴ − 4 v_TF⁴ = ((a r² − G M_o)/r)² ≥ 0：全定义域 v(r) ≥ √2 v_TF 且远场 a ≫ a_o 发散为 √(a r) → ∞（不收敛至 Tully–Fisher 平坦尾 v⁴ = a G M_o；若把 a_o 换作 v²/r，只有在 a ≪ a_o 时才近似成立）。对假设旋涡星系（5×10¹⁰ M_⊙，v_obs = 165 km/s），Eq. (24) 在 r = 30, 50 kpc 飙升至 329.2, 415.9 km/s，且设其他向心贡献非负，假定平坦曲线对加性背景加速度的上限为 2.17×10⁻¹¹、1.49×10⁻¹¹ m/s²。原文点估计 a = 1.093×10⁻¹⁰ m/s² 为其 5.05–7.36 倍。(2) pp. 10–11 Eqs. (26)–(27) 与 Fig. 6：Eq.

## 依据

- [Dark matter and dark energy denote the gravitation of the expanding universe](https://doi.org/10.3389/fphy.2022.995977)
- [原投稿 #315](https://github.com/Ephemeral6/OpenSciLang/pull/315) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-508c6f871c9f/expanding-gravitation-consistency-audit.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
