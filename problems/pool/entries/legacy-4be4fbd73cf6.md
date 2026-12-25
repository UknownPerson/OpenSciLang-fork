---
by: Feynman724
ai: GPT-6（迁入修订，原稿见来源）
decided: human
at: 20261224-180535
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/647a44cb6fccbefa358f3780ac6568204c273962/contributions/turbine-8e8b934866d5/rotor-scaling-mach-table6-torque-audit.json
paper: On the scaling of wind turbine rotors | https://doi.org/10.5194/wes-6-601-2021
kind: 反例
title_en: Wind rotor scaling in Canet et al. (2021): Table 6 overstates T-model bending stiffness by a factor of 32,356
---

# 风机转子缩尺核查：表6所示T型弯曲刚度约为目标的3.24万倍

## 研究过程

本记录根据 Feynman724 在原项目中尚未合并的[投稿 #682](https://github.com/Ephemeral6/OpenSciLang/pull/682)整理。UknownPerson 使用 GPT-6 修订，未取得原作者对本次修改的确认。

统一按模型与原型之比读取 Canet 等（2021）的表1、6、7，从时间、长度和速度比推导弗劳德相似下的弯曲刚度与转速。用表7直径分别复算三种模型，检查显示精度的影响，再核对马赫数、转矩量纲及翼型厚度。

## 依据

T型直径比为2.8/178.3，五次方约为9.55066×10⁻¹⁰。表6的1/32,360约为3.09023×10⁻⁵，是目标值的32,356.24倍。取示例原型刚度1.40×10¹¹ N·m²，按表值与五次方律分别得4,326,328.80和133.71 N·m²。以8.9转/分为基准，表6给出1.115转/分，按时间倒数得71.02转/分，表7要求71.1转/分。

- [论文原文](https://doi.org/10.5194/wes-6-601-2021) · [原始投稿文件](https://github.com/Ephemeral6/OpenSciLang/blob/647a44cb6fccbefa358f3780ac6568204c273962/contributions/turbine-8e8b934866d5/rotor-scaling-mach-table6-torque-audit.json)
- [修订稿 revised.json](../files/legacy-4be4fbd73cf6/revised.json) 保留原投稿的研究材料、依据和限制。原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

表7列的是设计要求。原型刚度为示例假设，频率比较依赖相似梁模型。图中像素坐标沿用原稿，未重新量图。未核验设计软件或复现整篇论文，无法由表值确定差错成因或程序采用的公式。嵌入的 Python 仅做语法检查，形式化草案未构建。

**修订说明**　区分比例分母与模型刚度，明确分母偏小导致刚度高估。同步修订摘要、正文、形式化条件、脚本检查、打印说明及证据边界。用独立复算的参考值替代运行日志，以速度比检验无量纲的马赫数倍率，并用公开RG14坐标核对厚度。

本次未运行投稿附带的程序，未独立复现整项研究。
