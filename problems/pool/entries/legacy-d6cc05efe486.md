---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-154254
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-7993d46b8c7f/odd-harmonic-window.json
paper: Approximate Closed-Form Solutions for the Maxwell-Bloch Equations via the Optimal Homotopy Asymptotic Method | https://doi.org/10.3390/math10214118
kind: 反例
---

# Maxwell–Bloch 方程的 26 项奇次谐波近似解及其周期性

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d6cc05efe486/original.json) 中的 `draft.artifact`。

> Ene 等用 26 个奇次谐波给出 Maxwell–Bloch 方程的 OHAM 闭式解 (A1)，并称周期性足以只看 0≤t≤20。但只含 ω₀ 的奇次倍频意味着 v̄(t+π/ω₀)=−v̄(t)，其周期 51.83 是真解周期 13.4928 的 3.84 倍，非整数倍。高精度复算显示，(x,y,z) 误差在 [0,20] 内为 2.0×10⁻⁵，t≈21.22 后超过 0.01；t=25.92 时 (A1) 回到初值的 Oz 镜像点，真解却在下转折点附近。表 A1 的数值列本身也与参考解差 6.5×10⁻⁶，大于其所报 ε_v。

## 依据

- [Approximate Closed-Form Solutions for the Maxwell-Bloch Equations via the Optimal Homotopy Asymptotic Method](https://doi.org/10.3390/math10214118)
- [原投稿 #613](https://github.com/Ephemeral6/OpenSciLang/pull/613) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/maxwell-7993d46b8c7f/odd-harmonic-window.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
