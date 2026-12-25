---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-185857
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-975e24a71b27/column-support.json
paper: Above-aircraft cirrus cloud and aerosol optical depth from hyperspectral irradiances measured by a total-diffuse radiometer | https://doi.org/10.5194/amt-15-1373-2022
kind: 提案
title_en: A cloud-free synthetic spectrum fits the published grid with zero residual while assigning 0.04 of upper-layer aerosol optical depth to the grey cloud term. Boundary choices matter.
---

# 无云合成光谱在原拟合网格上可达到零残差，顶层气溶胶光学厚度中的 0.04 却归入了灰色云项

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b1a7062bae09/original.json) 中的 `draft.artifact`。

> 飞机上方与云顶上方的气溶胶光学厚度，只有在波长、上下边界和背景处理一致时才能直接比较。Norgren 等式 (11) 在 500 nm 不作扣除。一个无云合成谱在原文拟合网格上有零残差解，顶层气溶胶贡献 0.04 落入灰色云项。

## 依据

- [Above-aircraft cirrus cloud and aerosol optical depth from hyperspectral irradiances measured by a total-diffuse radiometer](https://doi.org/10.5194/amt-15-1373-2022)
- [原投稿 #345](https://github.com/Ephemeral6/OpenSciLang/pull/345) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-975e24a71b27/column-support.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
