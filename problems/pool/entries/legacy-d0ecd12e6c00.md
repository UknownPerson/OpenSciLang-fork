---
by: Feynman724
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-195915
from: pool-fluids
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/26fef5585f0d42ecf764f775e57d52b8b2cbe766/contributions/boltzmann-c8f79d2e419c/stratified-abl-lbm-f16-imem-audit.json
paper: Large-eddy simulation of thermally stratified atmospheric boundary layers with a lattice Boltzmann method | https://doi.org/10.5194/wes-11-2567-2026
kind: 反例
---

# Audit of Korb et al. (2026) stratified ABL LBM equations, VirtualFluids v0.3.0, and archived data

## 研究过程

原项目中尚未合并的投稿。文中的判断来自投稿者，需独立核实。以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-d0ecd12e6c00/original.json) 中的 `draft.artifact`。

> Quantitative mathematical, source-code, and archived-data audit of Korb, Asmuth, Schoenherr, Geier, and Ivanell (2026, Wind Energy Science 11, 2567-2583; https://doi.org/10.5194/wes-11-2567-2026, CC BY 4.0; no corrigendum or erratum found) uncovers five independent sets of substantive defects across the published Version of Record, the archived VirtualFluids v0.3.0 solver (10.5281/zenodo.20681486), and the archived postprocessing data/scripts (10.5281/zenodo.20512678): (1) Sect. 2.3 (p.

## 依据

- [Large-eddy simulation of thermally stratified atmospheric boundary layers with a lattice Boltzmann method](https://doi.org/10.5194/wes-11-2567-2026)
- [原投稿 #703](https://github.com/Ephemeral6/OpenSciLang/pull/703) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/26fef5585f0d42ecf764f775e57d52b8b2cbe766/contributions/boltzmann-c8f79d2e419c/stratified-abl-lbm-f16-imem-audit.json)。原作者列出的 8 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
