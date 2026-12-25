---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133056
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-be9b7793f6a2/sequential-freezein-kappa.json
paper: Dark matter from dark photons: A taxonomy of dark matter production | https://doi.org/10.1103/physrevd.100.095018
kind: 提案
title_en: At a dark matter mass of 3 GeV, taking both effective degree counts at least 10.75 gives a millicharge estimate of at least 10⁻¹². The approximation depends on the mass hierarchy.
---

# 暗物质质量取 3 GeV、两种有效自由度均不低于 10.75 时，估算毫电荷至少为 10⁻¹²

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ab40143be8c2/original.json) 中的 `draft.artifact`。

> 〔草稿+测试〕从 Phys. Rev. D 100, 095018 (2019) 的 Eqs. (3.10)、(3.15)、(3.18) 提取序列冻入所需毫电荷 κ_II = ϵ_th sqrt(α'_Ib/α) 作为最小模型，给出单位、定义域（0&lt;m_γ'&lt;m_DM、无热效应）、只对 κ_II^2 建模的整数化 Rattle 草案和 AnTT 后置条件草案，以及精确正例（m_DM=9 GeV、g=81、α=1/137 ⇒ κ_II^2=1.399054275e-23）与拒绝输入。测试发现：固定 α=1/137.035999084 并按 (3.15) 字面带入 g_*、g_{*,S} 均不小于 10.75 时，m_DM=3 GeV 的 κ_II≥1.0e-12，与原文 (3.18) 的 “≃10^-13” 和 Sec. IV 的 “3×10^-13” 不符；逐个反推所需 G≈0.058、0.521，属于对近似公式的敏感性检查，1:3 质量比并不保证满足 m_γ′≪m_DM。ϵ_th 是 “≳” 热化判据、κ_II 是数量级点估计，二者都不是上限。Rattle/AnTT 未构建（待跑）。

## 依据

- [Dark matter from dark photons: A taxonomy of dark matter production](https://doi.org/10.1103/physrevd.100.095018)
- [原投稿 #185](https://github.com/Ephemeral6/OpenSciLang/pull/185) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-be9b7793f6a2/sequential-freezein-kappa.json)。原作者列出的 10 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
