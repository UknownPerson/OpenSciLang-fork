---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083459
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-model/local-law.json
paper: G. S. Ohm · The Galvanic Circuit | https://en.wikisource.org/wiki/Page:Scientific_Memoirs,_Vol._2_%281841%29.djvu/490
kind: 提案
---

# 欧姆英译本第 416 页的单段关系

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7ede1a428765/original.json) 中的 `draft.artifact`。

> 单段关系见欧姆英译第 416 页。检验材料线性时应允许实数电阻，并区分测量误差和整数表示误差。对非负输入就近取整、正中进位，若只要求舍入结果能由 u8、u16 表示，绝对误差上确界为 32,895.25 V，取不到。以正真值为分母的相对误差最大为 300%。例 9.8 的 3 mA 在整安培下舍为零。提议增设毫安接口及两条 AnTT 引理，均待构建。

## 依据

- [G. S. Ohm · The Galvanic Circuit](https://en.wikisource.org/wiki/Page:Scientific_Memoirs,_Vol._2_%281841%29.djvu/490)
- [原投稿 #33](https://github.com/Ephemeral6/OpenSciLang/pull/33) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-model/local-law.json)。原作者列出的 12 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
