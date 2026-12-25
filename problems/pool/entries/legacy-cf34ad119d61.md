---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-214516
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-4e244aca83a1/paired-aod.json
paper: Nocturnal aerosol optical depth measurements with modified sky radiometer POM-02 using the moon as a light source | https://doi.org/10.5194/amt-12-6465-2019
kind: 复核
title_en: If removing five equally weighted duplicate pairs explains the 532 nm totals, at least one duplicate must have an absolute difference above 0.328, even allowing for rounding.
---

# 若 532 nm 等权合并行只剔除了五对重复记录，即使容许舍入，至少一对重复记录的绝对差也须超过 0.328

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cf34ad119d61/original.json) 中的 `draft.artifact`。

> Uchiyama 等（2019，doi:10.5194/amt-12-6465-2019）表4的 532 nm 气溶胶光学厚度比较中，日、月组共 1894 条，合并行 1889 条。若仅去掉五条完全重复的等权配对，按 Bias 和 RMSE 显示中心值可构造相容差值；允许四位小数舍入后，任何相容构造仍须有一条重复记录的绝对差超过 0.328。若原始配对无此大差异，就能排除这一解释。表格本身不能确认重复，也不能把两组共有的偏差归因于月光标定。

## 依据

- [Nocturnal aerosol optical depth measurements with modified sky radiometer POM-02 using the moon as a light source](https://doi.org/10.5194/amt-12-6465-2019)
- [原投稿 #403](https://github.com/Ephemeral6/OpenSciLang/pull/403) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-4e244aca83a1/paired-aod.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
