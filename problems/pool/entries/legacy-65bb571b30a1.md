---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-081600
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-attack/interface-and-premise.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law
kind: 反例
---

# 电压降计算中另外四组边界输入

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-65bb571b30a1/original.json) 中的 `draft.artifact`。

> 在 narrow-sum 之外再给四个能骗过内核调用方的输入：电流与电阻参数互换、整数除法反解 S = A/L、取整后再送入整数内核、把非欧姆元件当作欧姆元件。前三个是实现或翻译缺陷，第四个是物理前提失效。另做了契约空洞性检查，在 ℕ 层面没有找到恒真 ensures 或恒假 requires。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/9-4-ohms-law)
- [原投稿 #11](https://github.com/Ephemeral6/OpenSciLang/pull/11) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/voltage-attack/interface-and-premise.json)。原作者列出的 5 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
