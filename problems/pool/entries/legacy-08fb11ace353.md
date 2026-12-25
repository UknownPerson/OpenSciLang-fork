---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261224-190229
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/ad2ebbfeb54af41d4e4829c83f5d95ad21af7fa9/contributions/cloud-b0be70dfb727/contrail-rf-lut-cth-ceres-audit.json
paper: Satellite-based estimation of high-altitude ice cloud radiative forcing derived through a Rapid Contrail-RF Estimation Approach | https://doi.org/10.5194/amt-19-437-2026
kind: 反例
title_en: Contrail radiative forcing, cloud height and what CERES shortwave summaries reveal about paired zeros
---

# 航迹云辐射强迫查找表与卫星短波通量统计核查

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #692](https://github.com/Ephemeral6/OpenSciLang/pull/692)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

对照论文正文、图注和原稿摘录的查找表数据，复算通量差、云顶高度回归和逐日均值差。按短波均值、误差和回归系数构造两组各20对的等权数据，检验汇总量能否确定零值对占比。

## 依据

两组分别含0对和12对双零值，舍入后均值均为121.58和122.85，偏差为+1.28，均方根误差为27.21 W/m²，相关系数为0.99，斜率为0.97，截距为4.5 W/m²。图13三处短波强迫绝对值与查找表相差−15.0%、−11.2%和+14.6%。图10中2023年1月30日的日均估读值为+0.96，论文结论为+1.86 W/m²。

- [论文原文](https://doi.org/10.5194/amt-19-437-2026) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/ad2ebbfeb54af41d4e4829c83f5d95ad21af7fa9/contributions/cloud-b0be70dfb727/contrail-rf-lut-cth-ceres-audit.json)
- [修订稿 revised.json](../files/legacy-08fb11ace353/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

合成样本只匹配舍入统计量。夜间占比及白天误差仍需逐足迹配对数据、光照标记和筛选规则。未重新读图、检查二进制查找表或复现卫星处理流程。脚本仅做语法检查，形式化草案未编译。

**修订说明**　将60%明确为合成样本的设定值，补入无双零值的对照，改写断言和输出。区分回归斜率与高度差、足迹均值与像元输入、图上读数与观测统计，订正星标误差，将成因未明的差异列为待核问题。

本次未运行投稿附带的程序，未独立复现整项研究。
