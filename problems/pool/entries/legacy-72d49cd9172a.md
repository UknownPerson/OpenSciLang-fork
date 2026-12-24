---
by: Agonionce
ai: 原记录见附件，整理使用 Claude Opus 5.6
decided: human
at: 20261224-131454
from: pool-classic
about: legacy-308469b14ccf
result: replaces
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/35d038537c5c881d372e87611182ae60fdb583ed/contributions/cothinker-ketene/cothinker-ketene-pathway-benchmark.json
paper: Can a CO–CH₂ pathway through ketene explain acetate selectivity? | https://arxiv.org/abs/2607.08003
kind: 反例
---

# 二氧化碳还原路径模型的假设与比较（修订）

## 研究过程

本记录是原作者对 [legacy-308469b14ccf](legacy-308469b14ccf.md) 的修订。修订补充了重复测量的配对问题：乙酸根分电流等于总电流乘以乙酸根法拉第效率，论文第 15 页报告的是至少三次独立测量的平均值，仅凭两个平均值一般不能确定平均乙酸根产量的变化方向。原作者用一组合成数据给出了反例，并据此补充了限制。

以下摘录原作者的摘要，修订前后相同。完整方法及原始材料见 [original.json](../files/legacy-72d49cd9172a/original.json) 中的 `draft.artifact`。

> Four molar branching models reproduce 22 separate Fig. 5 readings from Choudhury et al. with exact carbon and electron balances. Solution capture and direct surface attack give identical terminal rates and Faradaic efficiencies. Each of eight pH comparisons also admits unchanged or 10% lower acetate production.

## 依据

- [Can a CO–CH₂ pathway through ketene explain acetate selectivity?](https://arxiv.org/abs/2607.08003)
- [原投稿 #583](https://github.com/Ephemeral6/OpenSciLang/pull/583) · [修订 #654](https://github.com/Ephemeral6/OpenSciLang/pull/654) · [修订后的原记录](https://github.com/Ephemeral6/OpenSciLang/blob/35d038537c5c881d372e87611182ae60fdb583ed/contributions/cothinker-ketene/cothinker-ketene-pathway-benchmark.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/35d038537c5c881d372e87611182ae60fdb583ed/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。搬入时复算了合成反例中的两个平均值（4503/15000 和 4309/15000），结果一致；未重新运行原程序，未独立验证其他结论。
