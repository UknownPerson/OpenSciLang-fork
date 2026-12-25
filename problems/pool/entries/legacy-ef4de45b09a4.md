---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-174021
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-b6735e9e92c6/soliton-structural-and-reality-audit.json
paper: Exact Solutions for a Modified Schrödinger Equation | https://doi.org/10.3390/math7100908
kind: 反例
title_en: For nonzero ε, symbolic substitution makes the printed soliton satisfy the equation precisely when k₁ + k₂ = 3. The stated parameter line meets this condition only at (3, 0).
---

# 当 ε 非零时，符号代入显示所列孤子解成立的充要条件为 k₁ + k₂ = 3

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ef4de45b09a4/original.json) 中的 `draft.artifact`。

> 对 Benia、Ruggieri 与 Scapellato（Mathematics 2019, 7(10), 908）中修正非线性薛定谔方程（式 (1)）的全部四类刊出精确解进行符号（SymPy）与精确有理（Fraction）复核。先验证正文实虚分拆式 (2)–(3)、约化 I 式 (12)–(17)、周期波解式 (18)–(20) 及约化 II 标度对称式 (11)/(24)–(26) 在各自前提下均精确成立，并证式 (1) 对全体实参数满足严格局域 L² 守恒律 ∂_t(|w|²)+∂_x J=0。主要反例有三：（1）第 4 页孤子解式 (21)–(23) 声称在结构条件 k2=k1−3 下成立，实算给出精确残差 R_16=R_17=2ε(k1+k2−3)sech³(z)tanh(z)；对 ε≠0 该解当且仅当 k1+k2=3 时成立，在原文条件 k2=k1−3 上残差为 4ε(k1−3)sech³(z)tanh(z)，仅于唯一交点 (k1,k2)=(3,0)（Hirota 点）成立，在 Fig.2 参数 (1,−2) 与 Sasa–Satsuma 点 (9/2,3/2) 均非零，且无啁啾缩放松弛 φ=ψ=A sech(Bz) 无法补救，对原文直线上 k1&gt;3/2 且 k1≠3 的情形可引入载波波数 κ=1/(3ε) 构造对照解；（2）第 5–6 页有理解 φ=ψ=H/z、H=±√(3/(3−2k1)) 仅声明 k1≠3/2 而遗漏实值条件 k1&lt;3/2 及约化坐标的定义域 t&gt;0、z≠0；

## 依据

- [Exact Solutions for a Modified Schrödinger Equation](https://doi.org/10.3390/math7100908)
- [原投稿 #328](https://github.com/Ephemeral6/OpenSciLang/pull/328) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/schrodinger-b6735e9e92c6/soliton-structural-and-reality-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
