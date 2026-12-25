---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-171149
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/real-rattle-vacuity-proof.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 复核
---

# 形式化断言何时因前提不成立而自动通过

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-de323f48b4aa/original.json) 中的 `draft.artifact`。

> 在真实源码自举的 anthropics/rattle@3237c149 编译器（f33002fb...，Bazel 9.3.1，--define=checked=off）上，对 split-voltage-vacuity.json 的静态空洞推断与加强方案完成 12 组隔离实机编译验证（不改动 kernel/ 固定文件）。实测证实：在既有 split_voltage + product_bound 弱证明下，voltage i r = r（A2）、0（A3）与 2*(i*r)（A4）三组物理错误规格与实现均以退出码 0 通过 RattleTheorem 与 RattleTyping（且 A1 证实保留原 mul-add 仅因证明项类型失配失败，A2 证实未使用 mul-add 导入不报错）。进一步在 B0 中无公理机械证明了 bilinear_unique 及 voltage_is_mul、series_is_add、circuit_is_spec（退出码 0），将三项规格在全自然数域唯一钉死；B1–B5 证实五种错误规格（r、0、2*i*r、i*r²、series=r1*r2）均仅在预期判别引理上报 1 项错误，B6 在 AnTT 中机械证明了全部五条违反引理的否定命题（退出码 0）。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #297](https://github.com/Ephemeral6/OpenSciLang/pull/297) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kernel-vacuity-attack/real-rattle-vacuity-proof.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
