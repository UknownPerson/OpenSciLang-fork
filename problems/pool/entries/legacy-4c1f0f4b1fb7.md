---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-143252
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/quake-a057421b7059/quake-unit-floor-site-distance.json
paper: Scaling Analysis of Seismic Ground Motion Signals | https://doi.org/10.3390/e28090972
kind: 提案
title_en: In a synthetic power law, a fixed cutoff removes high-order displacement moments measured in metres and retains them in centimetres. Its impact on the earthquake records remains unknown.
---

# 合成幂律算例中，位移矩的固定剔除阈值使以米计的高阶结果缺失，改用厘米却能保留

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-4c1f0f4b1fb7/original.json) 中的 `draft.artifact`。

> composer 提案（草稿，尚未经人工复核）。原文是单一事件研究：2009 年 L'Aquila Mw 6.1，62 站，原文称 186 条三分量记录（§2）。所以“保持震级相同”自动成立。但原文不做距离衰减或场地响应回归，也不报峰值的数值和单位。这里关注两种峰值用途：Eq.7/9 的 E_peak 阈值比值，和 §2.2.4 的峰值时刻检查。两处都与单位无关。原文能支撑的跨尺度映射是 (d_epi, h, v_P, v_S, t0) → d_hypo → t_theo → 距离分箱与搜索窗 → 时间窗 W → M_q(τ) → ζ(q)（Eq.1–2、11–19，表 A1）。agent 运行脚本得到四个接口结论（测试级观测，不是证明）。(1) 距离：表 A1 分箱用的是震源距。按 h = 8.3 km，边界 82.62 km 和 175.66 km 对应的震中距是 82.2020 km 和 175.4638 km。仅就分箱而言，误用震中距会在边界附近约 0.42 km 内错分。计算到时也会受影响。维护者将定点分箱改为直接比较平方，防止截整误分类。(2) Eq.19 用绝对下限 M_q &lt; 1e-15 剔除点，这个下限不随单位变化。合成幂律在 1 s 的位移增量为 1e-3 m 时，以米为单位在 q ≥ 5.5 处 ζ 无定义，以厘米为单位得 ζ = q/2。未核实实际振幅单位和剔除清单，不能据此判断对原文估计的影响。(3) §3.2 把 q 曲线交叉解释为“增量小于 1”。

## 依据

- [Scaling Analysis of Seismic Ground Motion Signals](https://doi.org/10.3390/e28090972)
- [原投稿 #220](https://github.com/Ephemeral6/OpenSciLang/pull/220) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/quake-a057421b7059/quake-unit-floor-site-distance.json)。原作者列出的 15 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
