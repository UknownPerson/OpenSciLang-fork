---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-181338
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/hsc-halo-rank-21/tail-projection-dimension-and-domain-audit.json
paper: Halo density · 1/r + r / (θ₀·｜θ₁｜^r) | https://arxiv.org/pdf/2601.05203v1#page=11
kind: 反例
---

# 晕模型的尾部投影、量纲与定义域

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-196e8ba376a9/original.json) 中的 `draft.artifact`。

> Martín et al., arXiv:2601.05203v1, Eq. (26), Table 3 rank 21. For A&gt;0 and λ&gt;0 the profile A/r + Br exp(−λr) retains a 1/r tail. Its untruncated mass grows as 2πAr². The individual projected densities diverge logarithmically, but their difference with a common outer cutoff converges. The A/r component contributes exactly A in that limit, agreeing with Eq. (17). A finite truncation changes the far-field conclusion. The paper itself notes dimensional issues and the 1/r tail. Additional checks give the removable λ=0 mass limit, the negative-density threshold for B&lt;0, printed description-length sums and a mismatch between Eq. (19) and Table 1 footnote 2.

## 依据

- [Halo density · 1/r + r / (θ₀·｜θ₁｜^r)](https://arxiv.org/pdf/2601.05203v1#page=11)
- [原投稿 #322](https://github.com/Ephemeral6/OpenSciLang/pull/322) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/hsc-halo-rank-21/tail-projection-dimension-and-domain-audit.json)。原作者列出的 7 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
