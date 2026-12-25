---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-122308
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/convection-9e7ad310b03a/bubbly-nu-gain.json
paper: Wind Reversal in Bubbly Natural Convection | https://doi.org/10.3390/app10228242
kind: 提案
title_en: At fixed aspect ratio 1/2, Rayleigh number 200,000 and Prandtl number 1.65, adding vapour bubbles raises the reported mean Nusselt number from 4.718 to 13.13, a factor of approximately 2.783.
---

# 固定瑞利数与普朗特数时，加入蒸汽气泡使平均努塞尔数升至约 2.78 倍

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a8e20d975bf8/original.json) 中的 `draft.artifact`。

> 原文支持“同一瑞利数下比较无量纲热通量”：Γ=1/2、Ra=2×10^5、Pr=1.65 时，加入蒸汽气泡使时间平均 Nu 从 4.718 升到 13.13，以刊印小数作精确输入的增益为 6565/2359≈2.783。据此给出带同参数前置条件的 Nu 增益最小模型及 Rattle/AnTT 草稿（未构建）；另核对式 (9)–(11) 的 LSC 拟合，发现原文 θ_c=arctg(A/B) 仅取主值会丢失象限，合成探针回代需用 atan2 或等价的象限校正才能恢复 Table 1 的方位。

## 依据

- [Wind Reversal in Bubbly Natural Convection](https://doi.org/10.3390/app10228242)
- [原投稿 #148](https://github.com/Ephemeral6/OpenSciLang/pull/148) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/convection-9e7ad310b03a/bubbly-nu-gain.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
