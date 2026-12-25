---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-195858
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-a6e8546bd7f5/spectral-pairing.json
paper: Spectral aerosol optical depth from SI-traceable spectral solar irradiance measurements | https://doi.org/10.5194/amt-16-4667-2023
kind: 提案
title_en: Using the wrong channel’s timestamps still produces 292 pairs. All miss the 120-second window, yet the mean aerosol optical depth difference changes by only 0.000051 across 286 shared rows.
---

# 错用 1020 nm 时间戳仍配出 292 对，实际全部超出 120 秒窗口

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ed1985f9649e/original.json) 中的 `draft.artifact`。

> Izaña 太阳光谱仪标称 1640 nm 的 QASUME-IR 和 BTS 产品实际在 1560 nm 附近取平均。120 秒窗下，正常配准和故意错用 1020 nm 时间戳都得到 292 对。错配全部超窗，共有 286 行的平均 AOD 差却只改变约 0.000051。

## 依据

- [Spectral aerosol optical depth from SI-traceable spectral solar irradiance measurements](https://doi.org/10.5194/amt-16-4667-2023)
- [原投稿 #366](https://github.com/Ephemeral6/OpenSciLang/pull/366) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/aerosol-a6e8546bd7f5/spectral-pairing.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
