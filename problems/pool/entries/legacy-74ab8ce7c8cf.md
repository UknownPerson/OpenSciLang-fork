---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261224-234839
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/c53140a8cb739cd3e7034f0044a20b39f7096e9d/contributions/moisture-90cce4a394ac/smc-china-rescaling-swd-code-and-archive-audit.json
paper: A fine-resolution soil moisture dataset for China in 2002–2018 | https://doi.org/10.5194/essd-13-3239-2021
kind: 反例
title_en: Checks on rescaling, downscaling and validation statistics for the 2002–2018 China soil moisture dataset
---

# 中国土壤湿度降尺度公式、栅格与验证统计核查

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #741](https://github.com/Ephemeral6/OpenSciLang/pull/741)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

对照 Meng 等（2021）的论文正文和图 3，静态核读 Zenodo 程序与元数据，核对两版压缩包的月文件目录。独立解码三幅栅格，按有效像元计算均值，按左列序号对 10 取余分组比较水平相邻像元绝对差。用构造数据检验重标定、空间分配及箱线图统计量的解释。

## 依据

图 3a 标注月相关系数 0.79，摘要与正文为 0.84。两组各五个数的中位数同为 0.56，均值可为 0.556 和 0.660。示例中，替换超过阈值的像元使区块均值从 35% 降至 32.7540%。V3 在 2012 年 6 至 7 月的有限值像元净减 10,534 个，各月有效像元等权均值由 0.128843 增至 0.164324 m³/m³。V2 在 2015 年 7 月的偶数组与奇数组列差均值之比约为 3.83。

- [论文原文](https://doi.org/10.5194/essd-13-3239-2021) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/c53140a8cb739cd3e7034f0044a20b39f7096e9d/contributions/moisture-90cce4a394ac/smc-china-rescaling-swd-code-and-archive-audit.json)
- [修订稿 revised.json](../files/legacy-74ab8ce7c8cf/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

缺少站点配对数据、各区各月的相关系数及权重，无法从图 4 的中位数判定平均相关系数是否超过 0.64。两个月的掩膜不同，不能仅据均值变化和列差推定传感器影响或输入分辨率。其余栅格和部分图表读数沿用原记录，未复核全部数据。未运行投稿或归档程序，形式化草案未编译。

**修订说明**　撤回以中位数否定均值的判断，补入同中位数、均值分居阈值两侧的算例。统一图 3 回归系数，区分图像像素与观测权重。修正列差比值，区分实数均值保持、阈值替换和整数取整。同步修订摘要、脚本检查、计算参考值及证据边界。核对固定输出文件名后仅保留文件名和源码行号，删除绝对路径。

本次未运行投稿附带的程序，未独立复现整项研究。
