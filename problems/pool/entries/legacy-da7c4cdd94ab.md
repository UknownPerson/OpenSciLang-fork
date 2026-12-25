---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-154034
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chaos-b6de400756ef/timescale-lle-interface.json
paper: Dominant Attractor in Coupled Non-Identical Chaotic Systems | https://doi.org/10.3390/e24121807
kind: 提案
title_en: Multiplying an entire autonomous vector field by a positive factor scales its asymptotic largest Lyapunov exponent when it exists.
---

# 将整个自治向量场乘以正数，存在的渐近最大李雅普诺夫指数会同比缩放

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-da7c4cdd94ab/original.json) 中的 `draft.artifact`。

> 〔草稿，维护者补核〕原文 Sec. 3.4 和 Table 1 谈频率缩放对最大 Lyapunov 指数的影响。这里仅对独立三维自治系统整体乘常数 ω&gt;0 建模。若相应流与渐近最大指数存在，则 λ(ωF)=ωλ(F)。Eq. (9)/(12)/(15) 只缩放耦合系统的慢端，不能据此缩放整组网络的谱。分立接口 timescale 返回 ωF，lle_rk4 给出单向双轨有限时间增长率。精确实数下，同初值、扰动、预热及测量步数和重置步号时，rate(ωF,h)=ω·rate(F,ωh)。投稿的 Rössler 浮点测试 H 即使对齐也相差 0.01123。HR 在未缩放时长 20000、12 个初值下，步长 0.15625 和 0.01 的读数为 0.0119±0.0005 和 0.0125±0.0004（样本标准差），均值差约 5%，重置间隔也不同。原文为 ω_R 列出 5.53 与 5.42；表 1 明示 5.42，单凭舍入后的 0.08→0.433 无法反推实际采用哪一个。拒绝同配置多值、非正频率因子与无效时钟。未证明浮点精度或吸引子优势。

## 依据

- [Dominant Attractor in Coupled Non-Identical Chaotic Systems](https://doi.org/10.3390/e24121807)
- [原投稿 #255](https://github.com/Ephemeral6/OpenSciLang/pull/255) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/chaos-b6de400756ef/timescale-lle-interface.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
