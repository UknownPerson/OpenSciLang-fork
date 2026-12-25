---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261224-225128
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/7355b42148ea6942194e72b9eeff55602ffdd460/contributions/evap-21890994b9a8/visea-radiation-code-and-table-audit.json
paper: Satellite-based near-real-time global daily terrestrial evapotranspiration estimates | https://doi.org/10.5194/essd-16-3993-2024
kind: 反例
title_en: VISEA radiation biases and Table 3 means under different site and land-cover selections
---

# VISEA 辐射偏差的站点覆盖与表 3 类别均值核查

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #731](https://github.com/Ephemeral6/OpenSciLang/pull/731)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

对照 Huang 等（2024）的正文、公式及数据说明，将归档代码线索与实际运行版本分开。按站点编号核对稿内净辐射（Rn）和向下短波辐射（Rd）的计数与总量，用模型总量除以观测总量再减一计算本站相对偏差，分别在全体、共有站点和经纬度分组内计算相关。对表 3 逐类复算，同时保留或剔除 AVHRR 七项指标均为零的 CSH、DNF 两类。

## 依据

Rn 共 149 站、269226 条，Rd 共 148 站、365348 条。剔除无 Rd 的 DK-Eng 后，Rn 剩 268406 条。共有站中 147 站的记录数不同。绝对经度与 Rn 相对偏差的相关系数从全体的 −0.6534 变为共有站的 −0.6950，与两项相对偏差之差的相关系数为 −0.5540。按 12 类和相同的 10 类分别计算，AVHRR 的月均方根误差类别均值为 26.29 和 31.55 毫米，VISEA 为 31.56 和 34.41 毫米。

- [论文原文](https://doi.org/10.5194/essd-16-3993-2024) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/7355b42148ea6942194e72b9eeff55602ffdd460/contributions/evap-21890994b9a8/visea-radiation-code-and-table-audit.json)
- [修订稿 revised.json](../files/legacy-fa3ccb95e01c/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

站点汇总没有逐日日期，等长也不能确认同日。论文涉及 ERA5-Land 和 CERES，归档代码与各次运行的对应关系未确认。空间相关不能判定误差成因。未独立核验原始 CSV、图表全部单元格、零值含义及各产品的共同站月。未运行投稿或归档程序，修订脚本仅做语法检查，形式化草案未编译。

**修订说明**　撤回由经度相关推定运行缺陷及跨样本排名的结论，补列共有站、分组和同类别计算。将时刻、单位、状态延续与蒸发分数问题改为有明确输入的示例，修正图 6 舍入解释。同步修订摘要、脚本检查项、输出说明、形式化草案和证据边界。

本次未运行投稿附带的程序，未独立复现整项研究。
