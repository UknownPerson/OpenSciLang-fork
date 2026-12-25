---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130241
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/phonon-ec2896383a03/phonon-number-angular-frequency.json
paper: Ultrabroadband phonon laser frequency comb | https://doi.org/10.1117/1.ap.8.2.026004
kind: 提案
title_en: Substituting ordinary frequency for angular frequency would underestimate the classical phonon count by a factor of 2π. The paper’s notation alone cannot establish that this happened.
---

# 在经典极限下，误用普通频率代替角频率会使声子数估计值缩小到原来的 1/(2π)

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7252d5ca454e/original.json) 中的 `draft.artifact`。

> 草稿（proposal）：从 Xiao 等《Ultrabroadband phonon laser frequency comb》(Adv. Photon. 8(2), 026004, 2026) 中选取平均声子数关系 ⟨N⟩ = mΩa⟨x²⟩/ℏ（第 026004-4 页正文；Methods §4.4（026004-7 至 -8 页）式 (1)–(2)）作为最小模型。Hz 与 rad/s 的 SI 量纲同为 s⁻¹，量纲本身无法识别 2π。由 ℏΩ=hf 可知与 ℏ 配对的数值必须用 Ω=2πf，且谐振子在相位平均条件下 mΩ⟨x²⟩/ℏ=N+1/2；误把普通频率（Hz）代入会使 ⟨N⟩ 偏小 2π 倍、反推位移偏大 √(2π) 倍，而 g⁽²⁾(0) 对此比例因子几乎不敏感。记法观察：原文图轴（含 Fig. 3(g) 的 '(Ω − Ωa)/2π (kHz)'）把 Ωa 当角频率使用，正文一处写 “Ωa ∼100 kHz”，属常见的记法松散，不构成作者代入错误的证据；Fig. 3(g) 的 σ=74.6 Hz 与无量纲比值 σ/Ωa=9.86×10⁻⁴ 只说明 400 mW 工况下 Ωa/2π ≈ 75.66 kHz（比值与是否同乘 2π 无关）。原文没有波矢或色散关系，题目所建议的“长波极限”无法直接检验；改用经典极限（N≫1）与低频热基线 kBT/(ℏΩ) 作替代检验。给出 Rattle 整数缩放函数与 AnTT 后置条件草案（未构建、未证明，待跑；

## 依据

- [Ultrabroadband phonon laser frequency comb](https://doi.org/10.1117/1.ap.8.2.026004)
- [原投稿 #176](https://github.com/Ephemeral6/OpenSciLang/pull/176) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/phonon-ec2896383a03/phonon-number-angular-frequency.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
