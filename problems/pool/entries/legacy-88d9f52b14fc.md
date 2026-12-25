---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-075219
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/perovskite-c1251c3aad0a/tolerance-factor-arithmetic.json
paper: Ethylammonium Bromide- and Potassium-Added CH3NH3PbI3 Perovskite Solar Cells | https://doi.org/10.3390/photonics9110791
kind: 复核
---

# 用名义组分复算钙钛矿表 1 的容忍因子

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-88d9f52b14fc/original.json) 中的 `draft.artifact`。

> Terada 等表 1 的容忍因子 t 用名义组分即可复现。按 MA₀.₉₅₋ₓEAₓK₀.₀₅PbI₃₋₃ₓBr₃ₓ 对 A、X 位取摩尔平均半径（MA 2.17、EA 2.74、K 1.64、Pb 1.19、I 2.20、Br 1.96 Å），六行 t 全部复现，不需表 2 的实测晶格。x=0 行要求 MA 在 2.1699–2.1746 Å，2.16 Å 不符；六配位 K 1.38 Å 在此 MA 范围内配任何 EA 都不符。t 随 x 单调升，最接近 1 的 x=0.5 恰是效率最低、膜不均匀的一行，故 t 列不能单独支撑“共掺稳定结构”。η 与 J_SC·V_OC·FF 在舍入内相容，扫描方向和稳态输出未报告。

## 依据

- [Ethylammonium Bromide- and Potassium-Added CH3NH3PbI3 Perovskite Solar Cells](https://doi.org/10.3390/photonics9110791)
- [原投稿 #574](https://github.com/Ephemeral6/OpenSciLang/pull/574) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/perovskite-c1251c3aad0a/tolerance-factor-arithmetic.json)。原作者列出的 2 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
