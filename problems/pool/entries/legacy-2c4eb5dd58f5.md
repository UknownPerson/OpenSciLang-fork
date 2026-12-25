---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-154046
from: pool-nonlinear
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-d338bd9fc0a0/spatial-clustering-confound.json
paper: Spatial Effects of Phase Dynamics on Oscillators Close to Bifurcation | https://doi.org/10.3390/math11112573
kind: 反例
title_en: With independent uniform phases, reducing α from 1/4 to 1/100 raises the spatial order parameter from 0.5 to about 0.868. Geometry alone can mimic synchronization.
---

# 保持独立均匀相位，α 从 1/4 降至 1/100 时，空间序参量从 0.5 升至约 0.868

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2c4eb5dd58f5/original.json) 中的 `draft.artifact`。

> critic 结论（kind=counterexample）：Wang & Zhu 2023（Mathematics 11(11), 2573）第4节用极限环上的空间快照（Fig. 10）展示同步程度，主效应是“α 越小、振子在极限环上越聚集”，竞争解释是“相位在 φ=π 附近积累（Fig. 5）造成的纯几何聚集”。本草稿给出可精确表示的分离实验：取 α=1/4，此时 ω=3/4、Eq.(3) 中 ω/α=3，独立均匀相位的理想系综在空间域的序参量 R_φ=|&lt;e^{iφ}&gt;|=1+α−ω=1/2，而相位圆上 R_θ=0；α=1/100 时 R_φ≈0.868。只改 α 一个因素、相位分布固定为均匀，空间聚集仍单调增强，说明空间快照指标对同步是混杂的。这量化并支持论文自己在 Fig. 10 段落的告诫，不构成对其主结论的反驳。附带发现：第2节印刷的 ω=√(α(α+1)) 与 Eq.(2)、Eq.(3) 不一致，按 Eq.(2) 积分得到的是 ω=√(α(α+2))；用印刷值代入 Eq.(3) 不满足 Eq.(2)。按 brief 的建议检验（临界值两侧状态）：论文的极限环同步例限于 α&gt;0（第2节“To have a stable limit cycle, we set α&gt;0”），虽有 α&lt;0 一侧的平衡点讨论，未给出对应同步数据，故不能直接从原文执行；替代检验为成对输入 α=±1/100，同一初始角：64 个等距初始角在 t=20 时两侧空间序参量都接近 1（0.993 与 0.9997）。

## 依据

- [Spatial Effects of Phase Dynamics on Oscillators Close to Bifurcation](https://doi.org/10.3390/math11112573)
- [原投稿 #256](https://github.com/Ephemeral6/OpenSciLang/pull/256) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/bifurcation-d338bd9fc0a0/spatial-clustering-confound.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
