---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-090231
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-b47234a77831/hts-resolution-baseline.json
paper: Improving on Atmospheric Turbulence Profiles Derived from Dual Beacon Hartmann Turbulence Sensor Measurements | https://doi.org/10.3390/app12125822
kind: 未得到结论
title_en: The optical turbulence model fixes its 5/3 exponent. In a synthetic step test, extending the fitting interval to 20–511 m reverses the reconstructed slope relative to the true slope.
---

# 光学湍流模型预设 5/3 次幂，无法按原文改变拟合区间比较指数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-e3c8b6d8c140/original.json) 中的 `draft.artifact`。

> 主论文用双信标 Hartmann 传感器测差分倾斜方差，再经权函数矩阵反演得到沿 511 m 水平路径的 Cn² 剖面。文中没有拟合任何标度指数：5/3 次幂内置于 Eq.(1)(2)，h^(-4/3) 是外加的高度换算。因此 brief 的“改变拟合区间比较指数”检验不适用，按 negative-result 提交。作为替代，在两种子孔径直径及两种路径几何假设下按 Eq.(1)(2) 数值构造矩阵，在原文 2.6% 奇异值阈值下算出分辨矩阵：常数输入的最大波纹在 [0,200] m 内为 17.5–26.5%，在 [0,300] m 内为 28.5–40.7%；合成阶跃的拟合区间延伸到 [20,511] m 时，重建斜率与真值反号。另发现原文正文未明确 Δθ 的取法，定义了 D 但未直接给出数值，HTML 式 (5) 使用未平方的二范数，与式 (4) 的二次目标一般不等价。对读论文的观测量是速度湍流强度，与 Cn² 变量定义不兼容。

## 依据

- [Improving on Atmospheric Turbulence Profiles Derived from Dual Beacon Hartmann Turbulence Sensor Measurements](https://doi.org/10.3390/app12125822)
- [原投稿 #76](https://github.com/Ephemeral6/OpenSciLang/pull/76) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/turbulence-b47234a77831/hts-resolution-baseline.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
