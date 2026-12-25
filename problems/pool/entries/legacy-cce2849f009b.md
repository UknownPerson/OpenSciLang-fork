---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-061437
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/claude-gg-294/cysteine-mirror-hairpin-reader-audit.json
paper: Mirror symmetry and long beta hairpins in copepod proteins | https://conjectures.claude.com/genome-gazing/294
kind: 提案
---

# 桡足类蛋白结构对称性的文献核对

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-cce2849f009b/original.json) 中的 `draft.artifact`。

> 对照 Claude Conjectures · Genome Gazing #294（v3 网页、v3_page.json 与全部配图）、Anthropic 技术报告 Yoon et al. (2026) 及 UniProt/RefSeq/AlphaFold DB v6/RCSB PDB/NCBI Datasets/PRIDE/ProteomeXchange/EuropePMC 公开原始记录，对“桡足类蛋白中半胱氨酸镜像间距形成二硫键阶梯稳定的超长 β 发卡”假说作 reader 考据与定量审计：(1) 明确区分“观测到的序列间距对称”（Fig. 1a 上半部）与“依赖结构预测/折叠假定的近邻判定”（Fig. 1b 与 Fig. 2 预设反平行 β 链右旋扭转接触对角线决定何种残基对算作“相邻”，Fig. 1a 底部与 Fig. 3 则直接展示 AlphaFold 预测模型）；全页零实验解析的桡足类结构，唯一实验结构为比例尺对照猪 protegrin-1（PDB 1PG1，溶液 NMR，18 aa，2 对二硫键）。(2) 原始序列与 AFDB v6 坐标直核：证实 A0A553NCY7（250 aa，信号肽 1–15，18 Cys，镜像和 289）索引差为 [12,8,16,8,12,8,16,8,25,...]（图注称“间隔”实为索引差 Δi 而非中间残基数 Δi−1；18 Cys 完全配对精确数为 17!! = 34,459,425，原页“34 million”为有效数字约数，相差约 1.33%；±44 位移保留 5/9 精确成立；

## 依据

- [Mirror symmetry and long beta hairpins in copepod proteins](https://conjectures.claude.com/genome-gazing/294)
- [原投稿 #489](https://github.com/Ephemeral6/OpenSciLang/pull/489) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/claude-gg-294/cysteine-mirror-hairpin-reader-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
