---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-012725
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-e1ef7ac199be/tld-table1-units.json
paper: Numerical Simulation of Sloshing Tanks with Shallow Water Model Using Low Numerical Diffusion Schemes and Its Application to Tuned Liquid Dampers | https://doi.org/10.3390/w17182703
kind: 反例
---

# 刚度、阻尼和质量能否还原单自由度系统参数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-472b0f77a43a/original.json) 中的 `draft.artifact`。

> Khanpour 等 (2025) 表 1 的 SDOF 刚度标为 4997.5 kN/m、阻尼 4.75 kN·s/m、质量 282 kg。按此单位，式 (22) 给 f_s≈21.2 Hz，并非正文的 0.67 Hz。改按 N/m、N·s/m 读则 f_s=0.6700 Hz、ζ=0.200%，与正文及 0.1%–1% 阻尼扫描相符。若 282 kg 无误，表头 KN 应为 N（质量改读 282 t 亦可自洽）。另外 §4.4 求解的线性浅水模型，其水箱频率按式 (13) 为 0.681 Hz，比式 (15) 高 1.2%。§3.5 称 H/L≤0.23 时式 (13) 足够准确，但在 H/L=0.23 处两式相差 8.1%。

## 依据

- [Numerical Simulation of Sloshing Tanks with Shallow Water Model Using Low Numerical Diffusion Schemes and Its Application to Tuned Liquid Dampers](https://doi.org/10.3390/w17182703)
- [原投稿 #622](https://github.com/Ephemeral6/OpenSciLang/pull/622) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/shallow-e1ef7ac199be/tld-table1-units.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
