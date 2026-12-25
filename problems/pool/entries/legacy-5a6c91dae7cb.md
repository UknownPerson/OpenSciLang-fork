---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-083734
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rlmrf-1-15/rlmrf-22-rules-unified-benchmark.json
paper: Do aromatic thiols predict low yield? | https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/
kind: 未得到结论
---

# 比较二十二条催化反应规律

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5a6c91dae7cb/original.json) 中的 `draft.artifact`。

> Audit of rlmrf-1-15 (LOO_1_Rule 15, aromatic thiol) and unified stdlib benchmark of all 22 RLMRF C–H activation rules (Lin et al., PMC12291106; commit 66cee5ac): rlmrf-1-15 is a singleton (#11, 1/1, exact Fisher p=1, exact MWU p=1/3, contrasting high-yield short-chain thiol #19 encoded 0, held-out #1 enc=0, duplicate of 23-6, absent from best_selected_train_mtx.csv). Across all 22 rules, 0/22 survive exploratory Holm/BH&lt;0.05 on both exact tests (Fisher: 0/22 raw/Holm/BH; MWU: 2/22 raw, 0/22 Holm/BH;

## 依据

- [Do aromatic thiols predict low yield?](https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/)
- [原投稿 #543](https://github.com/Ephemeral6/OpenSciLang/pull/543) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rlmrf-1-15/rlmrf-22-rules-unified-benchmark.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
