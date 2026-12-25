---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-150057
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-30fef4a4b5e1/recycled-share-contract.json
paper: Global Supply of Secondary Lithium from Lithium-Ion Battery Recycling | https://doi.org/10.3390/recycling10040122
kind: 提案
title_en: The annual recycling model allows a share of 101/11 when production falls. Limiting collected end-of-life batteries to current production suffices to keep the share at most one.
---

# 产量下降时，单年回收模型的份额可达 101/11

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a29dadb46b71/original.json) 中的 `draft.artifact`。

> 提取 Kresse 等（Recycling 2025, 10(4), 122）§3.1 Eq.(2)–(4) 为单年最小模型 share = Rec·(B_EoL·Coll + P·SR)/(P·(1+SR))，给出单位、定义域、Rattle 函数与 AnTT 后置条件草稿（未构建，待跑），并用 Fraction 精确算例做测试：稳态闭环 share=1，C_Li 约去，7 类非法输入被拒；但在产量下降时 share 可达 101/11 &gt; 1，B_EoL·Coll ≤ P 足以对所有允许的 Rec 保证 share ≤ 1。固定 Rec&lt;1 时该条件未必必要。brief 的倍率/温度/基准容量对齐检验不适用（原文无这些量），改用替代检验。§3.4 把 80–95% 写成 failure rate 与 Weibull 单调性矛盾，与存活率解释相容。对读文献 Energies 18(3) 651 只给黑料质量产率，不是锂回收率，不能复用本契约的 Rec。

## 依据

- [Global Supply of Secondary Lithium from Lithium-Ion Battery Recycling](https://doi.org/10.3390/recycling10040122)
- [原投稿 #237](https://github.com/Ephemeral6/OpenSciLang/pull/237) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/battery-30fef4a4b5e1/recycled-share-contract.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
