---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261225-020601
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/2b814dada8c2b4e00fd68e799b2afb449b4b0841/contributions/cloud-11e6a2518c7d/macquarie-island-access-am2-cre-failure-boundary-audit.json
paper: Assessing the cloud radiative bias at Macquarie Island in the ACCESS-AM2 model | https://doi.org/10.5194/acp-23-14691-2023
kind: 反例
title_en: Cloud overlap assumptions can change the sign of the annual cloud fraction contrast
---

# 云层重叠假设会改变模型与相机年均云量差的符号

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #762](https://github.com/Ephemeral6/OpenSciLang/pull/762)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

将论文第 4.1 节中相机晴空率的归一化与分层云量的合成方法分开检验。使用原投稿给出的日均资料汇总值，分别比较最大重叠和随机重叠两种情景。

## 依据

固定模型均值 0.8157，观测均值从 0.8087 换为约 0.8724，差值由 +0.0070 变为 −0.0567。另一个 701 日样本的两种重叠估计分别为 0.8172 和 0.9159，相差 0.0987，分列 0.8724 两侧。

- [论文原文](https://doi.org/10.5194/acp-23-14691-2023) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/2b814dada8c2b4e00fd68e799b2afb449b4b0841/contributions/cloud-11e6a2518c7d/macquarie-island-access-am2-cre-failure-boundary-audit.json)
- [修订稿 revised.json](../files/legacy-f94ebe7d162a/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

两种重叠情景都不是实测总云量。应先统一日期和缺测掩码，再估计配对偏差。未重新处理原始相机观测。

**修订说明**　将最大重叠解释为一种估算假设，纠正年均差值，限定偏差方向适用的样本和条件。

本次未运行投稿附带的程序，未独立复现整项研究。
