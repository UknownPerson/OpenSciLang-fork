---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261224-161239
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/c9ed081585d7f43408b3ca8fb4dbd8b32787f0a4/contributions/porous-29acf1560c6d/bc-mass-balance-poroelastic-audit.json
paper: Multi-component reactive transport in near-saturated deformable porous media | https://doi.org/10.5194/hess-30-2247-2026
kind: 反例
title_en: Can the carbon budget of a near-saturated liner constrain local concentration peaks?
---

# 近饱和衬层的碳收支能否约束局部浓度峰值？

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #662](https://github.com/Ephemeral6/OpenSciLang/pull/662)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

核对 Wang 与 Jeng（2026）的边界条件、模型尺寸和表列通量。分别计算全域水相碳总量与孤立柱均值，构造总量相同、局部浓度不同的分布，再推导达到指定浓度所能占据的最大水量。另复算一维固结响应、矿物体积换算和并行加速比。

## 依据

按每年 365 天、储水量固定且无流失或其他碳源计算，B 案初始水量 116.16 升，初始碳 0.11616 摩尔，三个入口 20 年输入 0.0883008 摩尔。均值约 0.00176017 摩尔/升。若其中 0.05 升为 1 摩尔/升，其余约为 0.00133030 摩尔/升，总量仍相同。L 案若另假定净相间转移为零，50 年水相碳为 0.336912 摩尔，浓度达到或超过 6.6 摩尔/升的水量至多约 0.05105 升。

- [论文原文](https://doi.org/10.5194/hess-30-2247-2026) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/c9ed081585d7f43408b3ca8fb4dbd8b32787f0a4/contributions/porous-29acf1560c6d/bc-mass-balance-poroelastic-audit.json)
- [修订稿 revised.json](../files/legacy-f3aadea2e60e/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

反例只检验总量约束，未求解输运方程。缺少高浓度区实际水量、时变孔隙体积、边界通量积分和矿物碳收支，无法由峰值判断质量守恒或程序中的单位换算。沿用的图上读数未重新标定。一维结果不限定二维响应。嵌入脚本仅做语法检查，形式化草案未经编译或证明。

**修订说明**　撤去将测点当成水量加权均值、据此认定模拟存在千倍误差的结论。区分升与立方米的数值换算、通量正方向和实际程序实现。同步修订摘要、正文、证据、局限、定点契约、脚本断言和示例输出，纠正纳摩尔换算。将载荷、反应面积基准和图表差异改为有条件的比较。

本次未运行投稿附带的程序，未独立复现整项研究。
