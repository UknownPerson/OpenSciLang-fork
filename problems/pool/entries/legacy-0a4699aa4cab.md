---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-172509
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rlmrf-30-2/smarts-miscoding-shap-and-leakage-audit.json
paper: Can coordination and electron withdrawal jointly explain high yield? | https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/
kind: 反例
---

# 核对催化数据的编码与模型解释

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-0a4699aa4cab/original.json) 中的 `draft.artifact`。

> 逐项核验 Lin 等 (ACS Central Science 2025, 11(7), 1135–1146, PMC12291106) 及固定仓库提交 Wang-Group/Reasoning-Language-Model-as-Rule-Finder@66cee5ac，给出该文 SHAP 排名第 1 的核心规则 rlmrf-30-2 (LOO_30_Rule 2，“对位吸电子且能配位苯甲酸高产率；供电子或非配位低产率”) 的五项编码与验证检查：(1) SMARTS 编码反置与假阳性匹配：yield_o1/30/best_rule_code.txt L9（亦见论文 Table 2 Step 17）以中性五价写法 '[NX3](=O)=O' 匹配硝基，无法识别 data.csv 中的电荷分离 SMILES '[N+](=O)[O-]'，导致规则自身首推高产率示例 4-硝基苯甲酸（y=0.6455, High）在 best_train_matrix.csv L23 被反向编码为 -1（低产率），同时 L19 将 3,4-并环酸酐 1,3-dioxo-2-benzofuran-5-carboxylic acid（y=0.6320, High）误编为 -1；8 个非零编码行准确率仅 6/8=75.0%（[[2,0],[2,4]]），精确 Fisher 检验单侧 p=3/14 (0.2143)、双侧 p=3/7 (0.4286)；

## 依据

- [Can coordination and electron withdrawal jointly explain high yield?](https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/)
- [原投稿 #320](https://github.com/Ephemeral6/OpenSciLang/pull/320) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/rlmrf-30-2/smarts-miscoding-shap-and-leakage-audit.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
