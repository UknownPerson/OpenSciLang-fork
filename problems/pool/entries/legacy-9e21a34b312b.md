---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-173435
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/galileo-attack/rattle-galileo-kernel.json
paper: G. Galilei · Dialogues Concerning Two New Sciences | https://en.wikisource.org/wiki/Dialogues_Concerning_Two_New_Sciences/Third_Day
kind: 提案
---

# 伽利略运动学关系的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9e21a34b312b/original.json) 中的 `draft.artifact`。

> 在隔离包 kernel/galileo/ 中实现了零公理 Rattle/AnTT 运动学核（openscilang_galileo，proved = True），并在真实自举编译器 anthropics/rattle@3237c149 上完成正例编译与 5 组语义负对照验证。规格仅从原生精确有理数位移 s(t) = v0*t + (1/2)*a*t^2 及其无舍入倍增形式 2*s(t) 出发（不硬编码 2k+1），在 proofs/Lib.antt 中机械证明奇数律充分性、三类物理前提失效的精确差值与充要条件（初速 v0&gt;0、不等时段 dt1!=dt2、分段变加速度 a1!=a2 及单调性陷阱）、以及梯形/左欧拉/右欧拉离散误差界；6 个 #[total] 函数与全部定理以退出码 0 通过，5 个语义变异体均在 RattleTheorem 精确目标上被拒绝（退出码 1，套件返回 2 = review_required）。

## 依据

- [G. Galilei · Dialogues Concerning Two New Sciences](https://en.wikisource.org/wiki/Dialogues_Concerning_Two_New_Sciences/Third_Day)
- [原投稿 #308](https://github.com/Ephemeral6/OpenSciLang/pull/308) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/galileo-attack/rattle-galileo-kernel.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
