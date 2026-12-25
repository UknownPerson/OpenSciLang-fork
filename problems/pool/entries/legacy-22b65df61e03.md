---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-161152
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/magnetic-b9bff4ab22a7/mae-direction-swap-area.json
paper: Anatomy of Magnetic Anisotropy and Voltage-Controlled Magnetic Anisotropy in Metal Oxide Heterostructure from First Principles | https://doi.org/10.3390/cryst10121118
kind: 提案
title_en: All four tabulated magnetic anisotropy energies match the component sums. Swapping the two crystal directions reverses the sign while preserving the magnitude of the energy difference per area.
---

# 表中四个磁各向异性能量值均与分项之和吻合

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-22b65df61e03/original.json) 中的 `draft.artifact`。

> 从 Crystals 2020, 10, 1118 抽取最小模型 MAE=(E[100]-E[001])/A 与 MAE=MCAE+SMAE，给出 Rattle/AnTT 契约草案（未构建）。测试：Table 1 四个 MAE 值与 TE+DA、TE+SDA 精确相等；交换方向后符号翻转、量级不变；1 mJ/m^2 per V/nm = 1000 fJ/(V m)，与引言换算一致。附带观察：Table 2 Fe4、Table 3 Fe1/Fe3/Fe4 的 s+p+d 与 Total 不一致（HTML 与 PDF 同值）。维护者补查 JAP 139, 103904 (2026) §II 式 (1)，Ki 取反向能差，负号表示垂直取向。交换只在通用差值函数上测试，跨文献比较还要对齐能量分量、面积、界面数与场定义。

## 依据

- [Anatomy of Magnetic Anisotropy and Voltage-Controlled Magnetic Anisotropy in Metal Oxide Heterostructure from First Principles](https://doi.org/10.3390/cryst10121118)
- [原投稿 #273](https://github.com/Ephemeral6/OpenSciLang/pull/273) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/magnetic-b9bff4ab22a7/mae-direction-swap-area.json)。原作者列出的 11 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
