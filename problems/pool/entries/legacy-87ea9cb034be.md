---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133136
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/galaxy-b2002e285283/kappa-threshold-misalignment.json
paper: Mass density structuring around galaxy formation sites: impact on galaxy basic properties | https://doi.org/10.1093/mnras/stag147
kind: 反例
title_en: In an unevolving synthetic galaxy sample, changing only the rotation thresholds raises the median axis ratio gap from 11/25 to 12/25. Threshold choice complicates comparisons across redshifts.
---

# 在没有演化的合成星系样本中，只改旋转分组阈值，轴比中位数之差就从 11/25 增至 12/25

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-87ea9cb034be/original.json) 中的 `draft.artifact`。

> 〔草稿+测试〕已读全文（arXiv:2601.13431v2，2026-03-19 版；OUP 出版版 PDF 返回 403，未读到）。主效应：在同一红移下，κ_rot 高（旋转主导）的中心星系所在 LV 的 c/a 轴比中位数更低（§5.1.2，Fig. 12，z=0 与 z=1 各自 KS 检验）。摘要称 "This effect increases from z = 1 to z = 0"。竞争解释有四条：(1) 所有 LV 的 c/a 随时间整体下降（§4.2.2、Fig. 7 首行），与 κ_rot 无关；(2) Fig. 12 第二行 κ_rot^CG 在 z=1 用阈值 &lt;0.3 / &gt;0.4，在 z=0 用 &lt;0.7 / &gt;0.9，分箱阈值没有对齐；(3) κ_rot 只对能算出 R_opt 的星系计算（脚注 9：z=0 为 121/151），z=1 的可计算子样本数未报告，两个红移的样本可能不同；(4) Fig. 12 没有按 M_LV 或 M_vir^{z=0} 分层，而 LV 形状与质量强相关（Fig. 7 e–h）。我用精确有理数玩具样本跑了检验：同一总体、零演化，只把 κ 阈值从 (0.3,0.4) 换成 (0.7,0.9)，c/a 中位数差就从 11/25 变成 12/25；κ 只做单调重标定时，用固定数值阈值的差值变化 2/25，用秩匹配阈值的差值变化为 0；

## 依据

- [Mass density structuring around galaxy formation sites: impact on galaxy basic properties](https://doi.org/10.1093/mnras/stag147)
- [原投稿 #187](https://github.com/Ephemeral6/OpenSciLang/pull/187) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/galaxy-b2002e285283/kappa-threshold-misalignment.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
