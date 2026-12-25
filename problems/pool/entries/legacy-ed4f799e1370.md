---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-173434
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/claude-gg-233/larmor-transverse-and-confound-audit.json
paper: Could sleep currents shift the phase of human MRI signals? | https://conjectures.claude.com/genome-gazing/233
kind: 提案
---

# 睡眠电流与磁共振相位假说中的混杂因素

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-ed4f799e1370/original.json) 中的 `draft.artifact`。

> 对照 Claude Conjectures Genome Gazing #233 (v3 网页与配图) 及原始公开数据集 OpenNeuro ds005127 v2.0.3 (OpenNeuroDatasets/ds005127@d2514e77)，对“人类睡眠慢波神经电流磁场直接改变 3T MRI 相位”假说作定量生物物理与统计审计，并给出可辅助区分磁场与流动/运动伪影的多回波检验方案：(1) 原始 BIDS 元数据核验与队列覆盖：ds005127 全库仅 16 名受试者（10+5=15 人占全库 15/16=93.75%，同机单中心 SIEMENS 3.0 T、单回波 TE=36 ms、TR=3.0 s、90° 翻转角 EPI），单层奈奎斯特频率 1/6≈0.1667 Hz 远低于所分析 0.3–2.5 Hz 频段，且按层号从低到高，隔层采集令同体积内奇→偶邻层时差绝对值为 1.50 s，偶→奇为 1.56 s；作为正向核验，有限 TE=36 ms 引起的 sinc 时间平滑衰减在 0.5/2.5 Hz 仅 0.05%/1.33%，且清醒视觉任务 ds008792 93/119 同号精确二项 p=4.938×10^-10；(2) Larmor 进动横向耦合界 vs 非敏感方向 3.33σ 泄漏：在 3.0 T、TE=36 ms 下，神经磁场横向分量 dB_perp 的一阶 Larmor 导数为零，等强纯横向与纯纵向静态场的相位响应之比约为 dB_perp/(2 B_0) 在 1 nT 时仅 1.667×10^-10；

## 依据

- [Could sleep currents shift the phase of human MRI signals?](https://conjectures.claude.com/genome-gazing/233)
- [原投稿 #317](https://github.com/Ephemeral6/OpenSciLang/pull/317) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/claude-gg-233/larmor-transverse-and-confound-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
