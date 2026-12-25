---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-133119
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-e65189b31897/elastic-coupling-interface.json
paper: Dark-Matter–Electron Detectors for Dark-Matter–Nucleon Interactions | https://doi.org/10.1103/6qqv-rl7q
kind: 提案
title_en: With four observed events, changing the assumed background from zero to four shifts the 95% Feldman–Cousins interval from [1.37, 9.76] to [0, 5.76]. The background assumption remains unspecified.
---

# 观测到四个事件时，背景假设从零改为四，95% 置信区间由 [1.37, 9.76] 变为 [0, 5.76]

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-a8a41e81832c/original.json) 中的 `draft.artifact`。

> 组合者草稿（草稿 + 测试，无已检查的证明）。把 PRL 135, 141803 (2025) 的 Eq. (1)（事例率）与 Eq. (2)（弹性核反冲的动力学结构因子）拆成两个接口：接口 A `structure_factor_elastic` 输出带 ρT 归一化的 S(q,ω)（量纲 [L^-3 E^-1]，等价于按质量分数 A_N/ΣA 加权的单核素项）；接口 B `rate_per_mass_eq1` 消费 S，输出单位靶质量事例率 R。逐项对齐了 ρT、m_N=A_N·u、μχn、F_med、F_N(Helm)、f_χ(v) 和阈值 ω_th，阈值与核素权重绑定。合成算例：WSi（W 原子分数 x=0.5 为假设）、阈值 0.73 eV、4.3 ng、180 h，重介子 mχ=50/100 MeV 时 Eq1∘Eq2 数值与教科书 dR/dE_R 公式相对差 1.2e-4 / 1.4e-5（测试，非证明）。拒绝的输入：KID TiN 阈值 200 meV 而 ω_ph^max≈70 meV，不满足 Eq. (2) 的 ω≫ω_ph^max 前提，接口 A 拒绝；原文也说 KID 约束主要来自多声子。按赛道检验改变背景假设：n=4 计数时 Feldman–Cousins 95% 区间在 b=0 为 [1.37,9.76]（下端&gt;0，是双侧区间而非纯上限，点估计 μ̂=4），b=4 时为 [0,5.76]；

## 依据

- [Dark-Matter–Electron Detectors for Dark-Matter–Nucleon Interactions](https://doi.org/10.1103/6qqv-rl7q)
- [原投稿 #186](https://github.com/Ephemeral6/OpenSciLang/pull/186) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/dark-e65189b31897/elastic-coupling-interface.json)。原作者列出的 13 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
