---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-140436
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-2fb14347318d/empirical-effective-pressure.json
paper: Basal conditions of Denman Glacier from glacier hydrology and ice dynamics modeling | https://doi.org/10.5194/tc-17-4705-2023
kind: 提案
title_en: The empirical effective pressure fraction falls from 1/4 at 500 m of ice to 1/25 at 2800 m. A dimensionless calculation avoids underflow in a tested edge case.
---

# 冰厚从 500 米增至 2800 米时，经验有效压力与覆冰压力之比从 1/4 降至 1/25

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e5676b67a67b/original.json) 中的 `draft.artifact`。

> 〔草稿与测试〕McArthur 等（2023）研究近稳态冰下水文与冰流反演，未提供同时段的面积、厚度与质量变化。本稿核对经验有效压力 N_E（式 7–9）、海水参数化 N_O 和 GlaDS 输出 N_G 的截断规则。实数模型在 0 &lt; ϵ &lt; γ − rl 时，N_E/p_i 随厚度递减。原参数给出 x≈2.020726，H̃≈1108.84 m，在 500 m 与 2800 m 处该比值为 1/4 与 1/25。若 g=9.81 m/s²，后者对应 999835.2 Pa。公式中 γ 与 rl 指水压分数，正文两处文字与公式不符。维护者复核发现域内反例，ϵ=0.2599 时显式计算 H̃ 会下溢为零。修订脚本改用无量纲比值，保留旧算法作负对照。数值回归只覆盖所列输入，未构建 Rattle 或证明 AnTT 契约。

## 依据

- [Basal conditions of Denman Glacier from glacier hydrology and ice dynamics modeling](https://doi.org/10.5194/tc-17-4705-2023)
- [原投稿 #204](https://github.com/Ephemeral6/OpenSciLang/pull/204) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-2fb14347318d/empirical-effective-pressure.json)。原作者列出的 13 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
