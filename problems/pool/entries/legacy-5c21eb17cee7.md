---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-214820
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/9833dd262e4e219e5e5cbc539b62b621f0966094/contributions/rain-870a1fa855ad/gptcast-ablation-leakage-and-metric-audit.json
paper: GPTCast: a weather language model for precipitation nowcasting | https://doi.org/10.5194/gmd-18-5351-2025
kind: 反例
---

# Quantitative, code, dataset, and checkpoint audit of Franch et al. (2025) GPTCast

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-5c21eb17cee7/original.json) 中的 `draft.artifact`。

> Independent quantitative, source-code, dataset-metadata, and pretrained-checkpoint audit of Franch et al. (2025, Geosci. Model Dev. 18, 5351-5371, GPTCast) verifies five compound contradictions across the paper, archived v1.0.0 repository, dataset CSVs, and Zenodo checkpoints: (1) Table 3 attributes all VQGAN reconstruction gains to MWAE vs. MAE loss, yet read-only inspection of the published checkpoints (vae_mae.ckpt vs. vae_mwae.ckpt) and Hydra configs proves the comparison simultaneously doubles bottleneck capacity (z_ch=embed_dim 4 -&gt; 8, codebook 4,096 -&gt; 8,192, +41,068 params) and shifts the pixel-to-LPIPS weight ratio 100x (1.0/1.0 -&gt; 10.0/0.1); Eq.

## 依据

- [GPTCast: a weather language model for precipitation nowcasting](https://doi.org/10.5194/gmd-18-5351-2025)
- [原投稿 #721](https://github.com/Ephemeral6/OpenSciLang/pull/721) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/9833dd262e4e219e5e5cbc539b62b621f0966094/contributions/rain-870a1fa855ad/gptcast-ablation-leakage-and-metric-audit.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

复核提示（GPT-6）：4,096 和 8,192 是参数量，码本条目数均为 1,024。

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
