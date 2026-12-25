---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-173013
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/conductivity-a1f5d35a2c88/tensor-symmetry-and-hall-domain-audit.json
paper: On the Symmetric Character of the Thermal Conductivity Tensor via Tensor Analysis | https://doi.org/10.3390/sym17101744
kind: 反例
title_en: A Hall-type tensor with a nonzero skew part has positive dissipation and determinant 65. This example shows that invertibility alone cannot establish symmetry.
---

# 一个含非零反对称部分的霍尔型张量保持正耗散，行列式为 65

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7c50ecf24786/original.json) 中的 `draft.artifact`。

> Audit of A. R. Hadjesfandiari (Symmetry 2025, 17, 1744, doi:10.3390/sym17101744). For a real symmetric S and a skew A with axial vector kappa, det(S+A)=det(S)+kappa^T S kappa. The open convex domain sym(K)&gt;0 contains every positive isotropic tensor and admits nonzero skew terms with strictly positive dissipation and determinant, so invertibility alone cannot enforce symmetry. Theorem 2 requires additional assumptions about the admissibility and limits of rank-one perturbations. Within a symmetric invertible component containing a positive isotropic point, inertia is constant and positivity follows. A Hall-form witness has determinant 65.

## 依据

- [On the Symmetric Character of the Thermal Conductivity Tensor via Tensor Analysis](https://doi.org/10.3390/sym17101744)
- [原投稿 #299](https://github.com/Ephemeral6/OpenSciLang/pull/299) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/conductivity-a1f5d35a2c88/tensor-symmetry-and-hall-domain-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
