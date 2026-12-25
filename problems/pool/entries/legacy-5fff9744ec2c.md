---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-161116
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/crystal-97a908afe78b/gyrotropic-scale-contract.json
paper: Photonic Topological States in a Two-Dimensional Gyrotropic Photonic Crystal | https://doi.org/10.3390/cryst9030137
kind: 提案
title_en: Assuming the normalized operating frequency corresponds to 4.28 GHz gives a lattice constant near 37.4334 mm. Rounding to whole micrometres requires at least 12 ppm frequency tolerance.
---

# 若归一化工作频率对应 4.28 GHz，可推得晶格常数约 37.4334 mm

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5fff9744ec2c/original.json) 中的 `draft.artifact`。

> 从 Sun 等 2019（Crystals 9:137）选两条量化关系做最小模型：§3.1 式(3)后的 γ=μd/(μd²−μf²)、κ=μf/(μd²−μf²)，以及 Fig.2 的无量纲工作频率 0.53442(2πc/a)。用 Fraction 精确复算原文参数：γ=175/528≈0.331439，κ=155/528≈0.293561，μ 横向块本征值 26.4 与 1.6。原文只给无量纲频率，未写晶格常数和真空波长；若假设工作频率就是材料参数所在的 4.28 GHz，则 a≈37.4334 mm、λ0≈70.045 mm，这一步是推断。契约由归一化频率、晶格常数和材料参考频率及容差检查频差，返回工作频率与真空波长；窗口容差 tol 由 agent 自选，原文没有给。以整数 μm 取 a=37433 μm 后至少需要 12 ppm 容差。对比文献 Peng 等 2022 不能直接复用双极化模型，原因是它不满足原文 p.3 的对偶约束 εd=μd、εf=−μf、ε⊥=μ⊥：Peng 只有 μ 旋性，ε=15.26 为标量，且只算 E 极化。Peng 的 μ 张量本身是厄米的，Δ=−0.2565≠0，原文 γ/κ 公式照样适用，得 γ≈−3.0409、κ≈3.6257；Δ&lt;0 不作为不兼容证据。Rattle/AnTT 草案未构建，待跑。

## 依据

- [Photonic Topological States in a Two-Dimensional Gyrotropic Photonic Crystal](https://doi.org/10.3390/cryst9030137)
- [原投稿 #271](https://github.com/Ephemeral6/OpenSciLang/pull/271) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/crystal-97a908afe78b/gyrotropic-scale-contract.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
