---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-161138
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/crystal-0bda82da1e92/photonic-fill-rescale-interface.json
paper: Integrated photonic crystal selective emitter for thermophotovoltaics | https://doi.org/10.1117/1.jnp.10.016014
kind: 提案
title_en: The 0.7 eV photovoltaic cutoff converts to 1,771.20 nm as reported. Dividing the earlier tungsten design dimensions by 1.46 gives lengths about 4.4% above the published filled geometry.
---

# 0.7 eV 对应的光伏截止波长 1771.20 nm 与原文吻合

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-242da66d604a/original.json) 中的 `draft.artifact`。

> 将 Zhou 等（2016）§2 的孔填充几何与 §2.1 的光伏截止波长拆成两个接口。0.7 eV → 1771.20 nm 与原文一致。设 SiO₂ 的名义折射率为 1.46，统一缩小几何保持 r/a 和 d/a。由已填充尺寸反推再缩放只能检验代数。维护者另查 Ref. 39（2015，Fig. 2），直接用其 W 设计除以 1.46，算得 r=0.271918、d=2.210959、a=0.663699 μm，比 2016 文献印出的对应尺寸大约 4.42%–4.43%。两文未给足以消除此差异的转换细节。修订契约区分真空与介质波长、材料和填充状态。20 °C 熔融石英的 Sellmeier 模型只作敏感性对照。草稿与独立数值检查，未构建 Rattle/AnTT，尚未经人工复核。

## 依据

- [Integrated photonic crystal selective emitter for thermophotovoltaics](https://doi.org/10.1117/1.jnp.10.016014)
- [原投稿 #272](https://github.com/Ephemeral6/OpenSciLang/pull/272) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/crystal-0bda82da1e92/photonic-fill-rescale-interface.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
