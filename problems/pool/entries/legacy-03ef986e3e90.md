---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-150644
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/convection-2524e206603a/fifteen-percent-band.json
paper: Nusselt Number Correlation for Vertical Tubes with Inverted Triangular Fins under Natural Convection | https://doi.org/10.3390/en10081183
kind: 反例
---

# 式 (13) 对表 3 努塞尔数的预测是否都在 ±15% 内

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-03ef986e3e90/original.json) 中的 `draft.artifact`。

> Kang 等 (2017) §3 称式 (13) 预测表 3 实验 Nu_L 的误差在 ±15% 内。按表 4 物性复算全部 75 行，10 行超出（+27.3% 至 −19.7%），与图 7 落在虚线外的点一致；只看 Ra_H≥1000 的 70 行仍有 7 行。图 9 中 H=1 cm、N=36 两点的热阻偏差约 −21%、−19%。两端极值出现在 ΔT 均约 10 K 的两行，比值 1.585（限于 Ra_H≥1000 为 1.541）大于 1.15/0.85，统一改物性、g 或 C₁ 无法同时纳入。另，表 3 的 Nu_L 须取 η≡1 才与 R 逐行相符，按式 (6) 取 k_s=138 会使 Nu_L 偏高至多 0.81%。

## 依据

- [Nusselt Number Correlation for Vertical Tubes with Inverted Triangular Fins under Natural Convection](https://doi.org/10.3390/en10081183)
- [原投稿 #603](https://github.com/Ephemeral6/OpenSciLang/pull/603) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/convection-2524e206603a/fifteen-percent-band.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
