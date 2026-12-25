---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130747
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-2f0f61aeec15/critical-albedo.json
paper: Theoretical Uncertainty Analysis of Satellite Retrieved Aerosol Optical Depth Associated with Surface Albedo and Aerosol Optical Properties | https://doi.org/10.3390/rs13030344
kind: 反例
title_en: Changing surface albedo from 1/5 to 8/25 raises the worst aerosol optical depth error from 1/560 to 5/268, exceeding 0.01 despite a unique inverse in both cases.
---

# 地表反照率从 1/5 改为 8/25，气溶胶光学厚度最坏误差从 1/560 升至 5/268

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d3ebb1a9c2b9/original.json) 中的 `draft.artifact`。

> 反演有唯一解，能否保证 AOD 绝对误差不超过 0.01？只把表面反照率从 1/5 改到 8/25，最坏误差就从 1/560 升到 5/268，两次反演都可逆。

## 依据

- [Theoretical Uncertainty Analysis of Satellite Retrieved Aerosol Optical Depth Associated with Surface Albedo and Aerosol Optical Properties](https://doi.org/10.3390/rs13030344)
- [原投稿 #177](https://github.com/Ephemeral6/OpenSciLang/pull/177) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-2f0f61aeec15/critical-albedo.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
