---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261225-043836
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/8abb8e1c9dc937ca34bf762b6e476726bed7a429/contributions/glacier-858206f610e8/naled-ert-cbe-isotope-audit.json
paper: Seasonal icings reveal subsurface water drainage of a Greenland Ice Sheet outlet glacier | https://doi.org/10.5194/tc-20-6263-2026
kind: 反例
title_en: A seven-point fit for ice core I10 differs from the regression coefficients in Figure 11
---

# 冰芯 I10 的七点拟合与图 11 的回归系数仍有差异

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #785](https://github.com/Ephemeral6/OpenSciLang/pull/785)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

从原投稿列出的 12 行 I10 同位素数据取 δ¹⁸O 为横坐标，取 δD − 8δ¹⁸O 为纵坐标，做含截距的最小二乘拟合。另取 10 至 105 厘米的七行，检查结果对深度区间的敏感性。

## 依据

全部 12 行的斜率为 −1.4068、截距为 −23.8621、R² 为 0.7007。七行的相应结果为 −1.9886、−36.0749 和 0.9983。七点拟合的 R² 可舍入为 1.00，但按两位小数显示的斜率和截距为 −1.99、−36.07，与投稿引用的图 11 数值 −2.01、−36.53 不同。

- [论文原文](https://doi.org/10.5194/tc-20-6263-2026) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/8abb8e1c9dc937ca34bf762b6e476726bed7a429/contributions/glacier-858206f610e8/naled-ert-cbe-isotope-audit.json)
- [修订稿 revised.json](../files/legacy-b504d77a344b/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复算使用投稿所附读数。没有原图拟合所用的观测清单和未舍入数据，无法据此确定样本选择过程和动机。

**修订说明**　将七行子集作为敏感性分析，删除对论文作者筛选过程及主观目的的推断。

本次未运行投稿附带的程序，未独立复现整项研究。
