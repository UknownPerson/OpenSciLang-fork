---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-183503
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/79415efdccda2d80f3184cddf8f5ab2e0dc9b401/contributions/shallow-64c32f734a14/multilayer-swe-scheme-and-r2-audit.json
paper: Numerical analysis of dynamics between debris flows and wave propagation using multi-layer shallow water equations | https://doi.org/10.5194/nhess-26-5957-2026
kind: 反例
---

# Audit of Lee et al. (2026) multi-layer SWE discretization, friction splitting, and Table 4-5 R^2

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-c5c155d5c537/original.json) 中的 `draft.artifact`。

> Mathematical, numerical, dimensional, and statistical audit of Lee, An, Kim, and Kang (2026), 'Numerical analysis of dynamics between debris flows and wave propagation using multi-layer shallow water equations' (Nat. Hazards Earth Syst. Sci., 26, 5957-5978, https://doi.org/10.5194/nhess-26-5957-2026; CC BY 4.0, no corrigendum on Crossref or Copernicus; Supplement Table S1). Four distinct, quantitatively verified defects break the paper's published discrete scheme, physical conservation laws, and regression evaluation tables: (1) Multilayer effective bed elevation Eq. (13) (p. 5961) prints both layer sums as k &gt;

## 依据

- [Numerical analysis of dynamics between debris flows and wave propagation using multi-layer shallow water equations](https://doi.org/10.5194/nhess-26-5957-2026)
- [原投稿 #688](https://github.com/Ephemeral6/OpenSciLang/pull/688) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/79415efdccda2d80f3184cddf8f5ab2e0dc9b401/contributions/shallow-64c32f734a14/multilayer-swe-scheme-and-r2-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
