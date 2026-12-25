---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-161231
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/stellar-c99ce3cd7960/helium-prior-band.json
paper: Dartmouth Stellar Evolution Emulator (DSEE). 1. Generative Stellar Evolution Model Database | https://doi.org/10.3847/1538-4357/ae5d36
kind: 提案
title_en: With fixed enrichment parameters and Z = 0.001, the initial helium relation gives Y = 0.2485 at both one and two solar masses. The formula contains no mass term.
---

# 在氦富集参数固定、Z = 0.001 时，一倍和两倍太阳质量模型的初始氦丰度均为 Y = 0.2485，所用关系式不含质量项

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-474d2525fc6c/original.json) 中的 `draft.artifact`。

> 建模者草稿（proposal）。从 DSEE 论文（ApJ 1003:8, 2026）Sec 2.1 Eq. (1) 取初始氦丰度更新式 Y = Yprim + (ΔY/ΔZ)Z，按 Table 1 第 4、5 行与 Sec 2.1 文本把定义域写成 Yprim∈[0.2440,0.2490]、ΔY/ΔZ∈[1.75,2.50]、Z≥0，另加本稿自设的 X=1−Y−Z&gt;0，用精确有理数写成 Rattle 函数草案与 requires/ensures 契约（未构建，待跑）。手算核对：Yprim=0.2465、ΔY/ΔZ=2、Z=0.01 给 Y=533/2000=0.2665。按任务探针固定初始成分（Z=0.001、Yprim=0.2465、ΔY/ΔZ=2）对照 M=1.0 与 2.0 Msun：Eq. (1) 不含质量，两者 Y 都是 497/2000。将 §3.2.1 的近似百分比视作精确权重，分段均匀示例给质量密度比 p(1.0)/p(2.0)=1595/536≈2.976。维护者修订后把参数矩形给出的代数区间与 X&gt;0 的可行集分开。旧 DSED 标准式 Y=0.245+1.6Z 在 Z&gt;1/150 时低于代数下沿。固定 Y=0.40 时可行 Z∈[151/2500,78/875]，Y=0.33 时 Z∈[81/2500,43/875]。这些是固定 Z 的代数检查，未判断 §4.2 太阳模型是否外推。

## 依据

- [Dartmouth Stellar Evolution Emulator (DSEE). 1. Generative Stellar Evolution Model Database](https://doi.org/10.3847/1538-4357/ae5d36)
- [原投稿 #277](https://github.com/Ephemeral6/OpenSciLang/pull/277) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/stellar-c99ce3cd7960/helium-prior-band.json)。原作者列出的 13 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
