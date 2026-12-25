---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-180854
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/scan-p190-and-barycentric-residuals.json
paper: J. Kepler · Harmonices Mundi | https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up
kind: 复核
---

# 开普勒 1619 年原始表格与质心修正

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b1836bb0a992/original.json) 中的 `draft.artifact`。

> 〔独立复核与扩展，kind=replication〕直接目视核验 Kepler 1619 年 Harmonices Mundi 原刊扫描页 pp. 189–191（archive.org n280–n282），并以 JPL DE440 采用的引力参数（GM_☉ = 1.32712440041279419×10²⁰ m³/s²）与 IAU 2012 精确天文单位（149,597,870.700 km）解决既有提案 same-center-boundary.json 留待核查的三项主要缺口（局限第 3、5、6 条）及 §6 Rattle 草稿缺陷：(1) 目视确认 p. 190（n281）第 VIII 条地球/土星例与第 XI 条 27:8 → 9:4 例，并新核验 p. 190 第 XI 条远/近日距续算与 p. 191（n282）第 XII 条平均角速法则：第 XI 条在略去开普勒第二定律角动量因子 (1−e²)^(1/4) 后，由 2 与 8 推得外行星 r_aph = 18 = 2a_1，对应退化边界 e_1 = 1（精确第二定律 ω_aph/n = √(1−e²)/(1+e)² = 1/4 实解为 e ≈ 0.6954、r_aph ≈ 15.26；对照小偏心率内行星 r_per = 3.6 对精确解 e ≈ 0.1024、r_per ≈ 3.5905 仅差 0.26%）；

## 依据

- [J. Kepler · Harmonices Mundi](https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up)
- [原投稿 #319](https://github.com/Ephemeral6/OpenSciLang/pull/319) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/scan-p190-and-barycentric-residuals.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
