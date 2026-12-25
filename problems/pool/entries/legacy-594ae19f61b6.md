---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261223-151744
from: pool-astro
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/solar-d7825e5963fe/hvg-lambda-and-complexity-defects.json
paper: Exploring complexity measures for analysis of solar wind structures and streams | https://doi.org/10.5194/npg-32-309-2025
kind: 反例
---

# 太阳活动序列的水平可视图指数和复杂度复核

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-594ae19f61b6/original.json) 中的 `draft.artifact`。

> Independent audit of Koikkalainen et al. (2025, Nonlin. Processes Geophys. 32, 309-327, doi:10.5194/npg-32-309-2025; no corrigendum on Copernicus or Crossref) reports four quantitative defects: (1) all 48 HVG decay exponents and 48 SDs in Table 1 (p. 316) are underestimated by an exact factor of 9/10 (-10%; true k=4..13 OLS slope is 10/9 = +11.11% higher) because L_fitting.py fits the 10-bin slice degree_freq[4:14] (excluding k=14 despite Sect. 3.3 claiming 4th to 14th degree) against np.linspace(4, 14, 10) (step 10/9), while HVG_fortran.f90 uses non-strict &lt;= on float32 instead of Eq. (1) strict &lt; (adding 895 spurious edges across 48 series;

## 依据

- [Exploring complexity measures for analysis of solar wind structures and streams](https://doi.org/10.5194/npg-32-309-2025)
- [原投稿 #609](https://github.com/Ephemeral6/OpenSciLang/pull/609) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/solar-d7825e5963fe/hvg-lambda-and-complexity-defects.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
