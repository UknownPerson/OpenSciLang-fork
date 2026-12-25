---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-070814
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/coulomb-source/primary-scan-and-kernel-audit.json
paper: C.-A. Coulomb · Premier Mémoire sur l'Électricité et le Magnétisme | https://archive.org/details/mmoiressurllectr00coul
kind: 反例
---

# 由原版扫描件检查库仑定律与模型假设

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-9f8a40efb840/original.json) 中的 `draft.artifact`。

> Primary-scan audit of Coulomb (1785 memoir, 1788 print / undated Bachelier reprint [cat. 1789?], pp. 570-576) and kernel/coulomb/ (Refs #25): exposes the micrometer-only trap (289/288 accepted vs 332639/373248 rejected), shows chord/cos geometry and relative wire softening worsen Trial 3's -10.8799% deficit, propagates coupled +0.5 deg shifts, and verifies calibrations.

## 依据

- [C.-A. Coulomb · Premier Mémoire sur l'Électricité et le Magnétisme](https://archive.org/details/mmoiressurllectr00coul)
- [原投稿 #527](https://github.com/Ephemeral6/OpenSciLang/pull/527) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/coulomb-source/primary-scan-and-kernel-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
