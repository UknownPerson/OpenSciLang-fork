---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-143944
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sea-d042a7cb6061/budget-vlm-taylor-and-qc-count-audit.json
paper: Application of quality-controlled sea level height observation at the central East China Sea: Assessment of sea level rise | https://doi.org/10.5194/os-21-2085-2025
kind: 反例
---

# 海平面收支、垂直地表运动与质量控制计数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-77e96c1c5afc/original.json) 中的 `draft.artifact`。

> Primary-source audit of Jeong et al. (Ocean Sci., 21, 2085–2099, 2025; CC BY 4.0 VoR, no corrigendum) traces I-ORS relative sea-level height (SLH), vertical land motion (VLM), validation statistics, and QC counts and establishes four quantitative internal contradictions: (1) Sea-level budget & VLM arithmetic (Sect. 3.3, Sect. 4, Fig. 12b): printed STERO (0.73 ± 0.34) + BARY (1.85 ± 0.02) + GIA (−0.11 ± 0.00) = 2.47 ± 0.34 mm yr⁻¹ (half-ULP [2.455, 2.485]), disjoint from printed Sum = 2.57 ± 0.35 mm yr⁻¹ ([2.565, 2.575]); GIA's share is misstated as '0.04 %' instead of −4.28% (100× decimal-to-percent error);

## 依据

- [Application of quality-controlled sea level height observation at the central East China Sea: Assessment of sea level rise](https://doi.org/10.5194/os-21-2085-2025)
- [原投稿 #597](https://github.com/Ephemeral6/OpenSciLang/pull/597) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/sea-d042a7cb6061/budget-vlm-taylor-and-qc-count-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
