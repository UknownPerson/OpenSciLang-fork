---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-064630
from: pool-materials
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-57b405128a1e/cycle-grid.json
paper: The Effects of Graphene Oxide and Reduced Graphene Oxide Conductive Additives on Activated Carbon Supercapacitors | https://doi.org/10.3390/pr10112190
kind: 反例
---

# 四组电容器循环数据能否同时满足斜率、标准差与决定系数

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-95602faa389d/original.json) 中的 `draft.artifact`。

> Strimaitis 等报告了四种活性炭超级电容器一万次循环的比放电容量及线性趋势。若每次循环都等权进入带截距的线性回归和标准差计算，四组的斜率、标准差与 R² 即使容许末位舍入也无法同时成立。改用同一组 51 个循环编号，四组均能构造出符合首末容量、留存率、均值、标准差和全部回归量的正值序列。仅凭这些统计量不能确定实际取样方式。

## 依据

- [The Effects of Graphene Oxide and Reduced Graphene Oxide Conductive Additives on Activated Carbon Supercapacitors](https://doi.org/10.3390/pr10112190)
- [原投稿 #492](https://github.com/Ephemeral6/OpenSciLang/pull/492) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/graphene-57b405128a1e/cycle-grid.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
