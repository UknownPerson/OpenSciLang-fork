---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133013
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/blackhole-708fabefb185/spin-resolution-confound.json
paper: Impact of black hole spin on low-mass black hole–neutron star mergers | https://doi.org/10.1093/mnras/stag652
kind: 反例
title_en: In the DD2 simulations, excluding zero spin raises R² for a linear fit of fast ejecta mass versus spin from 0.1588 to 0.6387. Resolution comparisons remain incomplete.
---

# 在 DD2 模拟中，去掉零自旋点后，快速抛射质量与自旋的线性拟合 R² 从 0.1588 升至 0.6387

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-8100ad84c01e/original.json) 中的 `draft.artifact`。

> 批评者核对（草稿和数值测试）。据 arXiv:2508.06341v2 表 1、2，固定黑洞/中子星质量 3.6/1.4 M⊙ 和 DD2 状态方程，在 a=0 至 0.5 的六个 HR 模型中，快速抛射质量 M_fast 与自旋的线性拟合 R²=0.1588，去除 a=0 后为 0.6387。五个相邻步有三个不超过 a=0 的 |HR−MR|=1.026×10^−5 M⊙，a=0.1→0.5 累积增加 1.243×10^−5 M⊙，a=0→0.5 净变化为 −0.280×10^−5 M⊙。这些比较只检验对单个参考差值和起点的敏感性。表 2 仅列 a=0、0.8 的 MR 值，故五个相邻步及上述两段累计变化的双端分辨率契约均未判定。a=0.8 时，动力学抛射总质量 M_ej 的 MR/HR≈6.65、NN/HR≈4.33，显示这一观测量对分辨率和中微子输运设置敏感。不能据此对其他观测量统一归因。另记录预印本表文之间的数值差异、单位核对及与 Foucart (2020) 的参数对读，未核 OUP 出版版。

## 依据

- [Impact of black hole spin on low-mass black hole–neutron star mergers](https://doi.org/10.1093/mnras/stag652)
- [原投稿 #182](https://github.com/Ephemeral6/OpenSciLang/pull/182) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/blackhole-708fabefb185/spin-resolution-confound.json)。原作者列出的 24 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
