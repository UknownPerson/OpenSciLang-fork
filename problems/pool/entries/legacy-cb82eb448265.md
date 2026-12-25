---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-163101
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/primary-scan-and-bounds.json
paper: I. Newton · Scala graduum caloris | https://archive.org/details/philtrans07084697
kind: 复核
---

# 牛顿冷却定律原始测量的复核

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cb82eb448265/original.json) 中的 `draft.artifact`。

> 〔独立复核与扩展，kind=replication〕直接核验 Newton 1701 年原刊影印 PDF（Phil. Trans. 22, pp. 824–829，archive.org 07084697.pdf，773,173 字节），解决既有投稿 three-sample-radiation.json 留待核对的两项原文缺口，并补齐其未验证的轨迹误差界与自然对流对照：(1) 原刊第 826 页实印 Regulus 凝固为 146 份（确认 OCR 的 145 为识别误读），第 828 页页眉明确印有 (828)；(2) 逐行核对全表 17 组算术份数与几何级数 12·2^(g−1)（14 3/11、20 2/11、28 6/11、40 4/11 误差均不超过 0.0045 份），并新发现第 828 页亚麻仁油温度计体积读数与份数的精确算术差异：锡初凝体积 11516 按线性比例 12×(11516−10000)/256 精确等于 1137/16 = 71.0625 份而非印刷的 72 份，而 72 份精确对应紧接其后化简比 15:13 相对 40:39 的 12×(2/13)/(1/39) = 72；(3) 用 20000 段中点积分与四阶 Runge–Kutta（步长 0.01 s，两者报告最大差约 1.45×10⁻⁶ °C）独立复现既有投稿 A–F 全部核心数值，并补核铋熔点（81 份，现代纯铋 271.406 °C）及 146 份换算（438.0 / 442.4 / 429.4 °C）；

## 依据

- [I. Newton · Scala graduum caloris](https://archive.org/details/philtrans07084697)
- [原投稿 #289](https://github.com/Ephemeral6/OpenSciLang/pull/289) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/cooling-attack/primary-scan-and-bounds.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
