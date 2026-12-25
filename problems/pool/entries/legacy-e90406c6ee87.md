---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261225-034121
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/169690c9bdeb514d70619ef6d9876fb9a1a8e130/contributions/solar-298d975cdf25/bow-shock-rh-dht-and-dataset-audit.json
paper: Solar wind magnetic holes can cross the bow shock and enter the magnetosheath | https://doi.org/10.5194/angeo-40-687-2022
kind: 反例
title_en: Reversing all three magnetic field components need not reverse the normal projection
---

# 磁场三个分量都反向，法向投影仍可保持正值

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #777](https://github.com/Ephemeral6/OpenSciLang/pull/777)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

对照论文式（10）至（12）区分航天器位置、上游速度和激波法向。用线性插值检查三个坐标分量变号是否足以推出法向投影过零。

## 依据

取端点磁场 (2, −1, 1) 和 (−1, 2, −1)，法向为 (1, 1, 0)/√2。三个分量各自变号，沿线性插值路径的法向投影恒为 1/√2。要用介值定理判定投影过零，还需连续投影在两端异号等条件。

- [论文原文](https://doi.org/10.5194/angeo-40-687-2022) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/169690c9bdeb514d70619ef6d9876fb9a1a8e130/contributions/solar-298d975cdf25/bow-shock-rh-dht-and-dataset-audit.json)
- [修订稿 revised.json](../files/legacy-e90406c6ee87/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

该例检验推理条件。论文的 26 个事件缺少逐事件重建所需的完整速度和法向数据，不能据此判断哪些事件出现了奇点或场比反向。

**修订说明**　将代表性参数算例与 26 个观测事件分开，给出分量反向而法向投影不变的反例。

本次未运行投稿附带的程序，未独立复现整项研究。
