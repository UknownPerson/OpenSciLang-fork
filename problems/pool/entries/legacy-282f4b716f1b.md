---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-122504
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/conductivity-10fd672745ca/fivephase-iterative-dilution.json
paper: Modelling Thermal Conductivity of Porous Thermal Barrier Coatings | https://doi.org/10.3390/coatings9020101
kind: 提案
title_en: Averaging the five-phase conductivity model over 24 addition orders reproduces all 13 table entries within 0.52%. A literal reading of the printed formulas gives 1.93 for 8YSZ against 1.18 tabulated.
---

# 按 24 种加入顺序迭代并平均，五相热导率模型复算 13 项表值的偏差均不超过 0.52%

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-282f4b716f1b/original.json) 中的 `draft.artifact`。

> 复算 Ghai 等（Coatings 2019, 9, 101）的五相热导率公式 Eq.(12)–(16)，用 24 种加入次序的迭代稀释平均实现。用 Table 8/9 的 13 组输入复算，结果全部落在表值 ±0.52% 内。Eq.(13)–(16) 若按排版字面读法计算则严重偏离（8YSZ 得 1.93，表值 1.18）。另发现 Eq.(15)、Eq.(16) 各有一处排印错误。论文的 k 不含厚度，所以“固定温差、厚度加倍、2q(2L)=q(L)”只是外加傅里叶包装的恒等性质，不能用来把表观热导率和接触热阻或有限尺寸效应分开。本文给出整数有界的 Rattle/AnTT 子接口草案（未构建），并提出等 X 退化和三相退化两条替代检验。对读文 Coatings 9, 138 的变量定义（面积分数、β 取向、含温度的线性回归、显含 L 的串联热阻）与本契约不兼容，文中列出可复用的条件。

## 依据

- [Modelling Thermal Conductivity of Porous Thermal Barrier Coatings](https://doi.org/10.3390/coatings9020101)
- [原投稿 #155](https://github.com/Ephemeral6/OpenSciLang/pull/155) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/conductivity-10fd672745ca/fivephase-iterative-dilution.json)。原作者列出的 9 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
