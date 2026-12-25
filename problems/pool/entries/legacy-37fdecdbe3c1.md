---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-130021
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-0047118e41fc/binding-energy-normalization.json
paper: Equibiaxial Strained Oxygen Adsorption on Pristine Graphene, Nitrogen/Boron Doped Graphene, and Defected Graphene | https://doi.org/10.3390/ma13214945
kind: 提案
title_en: For equal total binding energies, dividing by 33 atoms in the vacancy system and 34 in intact graphene raises the vacancy system’s per-atom value by about 3%.
---

# 若氧分子吸附总结合能相同，单空位与完整石墨烯体系分别按 33 和 34 个原子归一化，前者的每原子结合能就会高约 3%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-37fdecdbe3c1/original.json) 中的 `draft.artifact`。

> 从 Qu 等 (Materials 2020, 13, 4945) 抽出两条量化关系：Eq.(1) 等双轴应变 ε=(a−a0)/a0=(b−b0)/b0（域 −10%..10%），Eq.(2) 吸附结合能 Eb=(E_O2+E0−E1)/n，其中 n 是吸附体系全部原子数。给出 Rattle/AnTT 契约草案（未构建），以及带单位的正例和拒绝例。用标准库精确算术检查（测试等级）发现三处归一化问题：(1) 按原文建模，G–O2、G–N–O2、G–B–O2 的 n=34，G–D–O2 的 n=33，所以每原子 Eb 的比较对缺陷体系有 34/33≈1.030 的纯归一化偏差；(2) 按 Figure 2a 目测读数（约 0.35–0.44 eV/atom，ε=−0.10）乘以 n，相当于每个 O2 约 11.9–14.5 eV，这个量级需要原作者核实；(3) Figure 3 的应力单位是 GPa（体应力），正文没有给出单层的厚度约定，换成 N/m 时依赖未给出的 L_z；另外出版版 Figure 4（题注为杨氏模量）的图片纵轴是 "Stress (GPa)"，曲线与 Figure 3 目测相同。对读来源 (Condens. Matter 2025, 10, 10) 的 Eq.(5)、(31) 代入等双轴应变 u_ij=ε δ_ij、h=0，得到 a=b=1+(1−β)ε，即 Fermi 速度只做各向同性缩放，不打开能隙。

## 依据

- [Equibiaxial Strained Oxygen Adsorption on Pristine Graphene, Nitrogen/Boron Doped Graphene, and Defected Graphene](https://doi.org/10.3390/ma13214945)
- [原投稿 #165](https://github.com/Ephemeral6/OpenSciLang/pull/165) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-0047118e41fc/binding-energy-normalization.json)。原作者列出的 17 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
