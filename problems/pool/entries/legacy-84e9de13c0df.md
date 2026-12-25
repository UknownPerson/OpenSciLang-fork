---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083507
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/sine-lines-domain.json
paper: R. Descartes · La Dioptrique | https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29
kind: 提案
---

# 用半弦重读笛卡尔的折射定律

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-84e9de13c0df/original.json) 中的 `draft.artifact`。

> Descartes 衡量折射用的是同一个圆上的半弦 AH、IG，不用角度。建议形式化时也只比较长度，写成 n1·h1 = n2·h2，并把 n1·h1 ≤ n2·R 作为有解前提。光从玻璃射向空气、入射角 45° 时，这个前提不成立，属于全反射；原文第 23 页只讲球弹回，推广到光是现代推论。浮点 asin 在临界角报错是数值问题，两者要分开记录。契约草案构建待跑。

## 依据

- [R. Descartes · La Dioptrique](https://fr.wikisource.org/wiki/Page:%C5%92uvres_de_Descartes,_%C3%A9d._Cousin,_tome_V.djvu/29)
- [原投稿 #46](https://github.com/Ephemeral6/OpenSciLang/pull/46) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/snell-model/sine-lines-domain.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
