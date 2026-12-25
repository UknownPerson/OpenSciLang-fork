---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261222-081654
from: pool-matter
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ferro-65c0749c1367/merz-sign.json
paper: Polarization Switching Kinetics in Thin Ferroelectric HZO Films | https://doi.org/10.3390/nano12234126
kind: 反例
---

# 铁电翻转时间公式中电压增大对指数项的影响

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-b224ee15004c/original.json) 中的 `draft.artifact`。

> Kondratyuk 与 Chouprik 式 (6) 刊印为 t_Lorentz=t_inf·exp(V_set/V_α)。代入表 1 第 2 行 t_inf=0.1 ns、α=13 MV/cm 和 10 nm 膜厚，按刊印的带符号 V_set，−2.5 V 和 −5 V 只得 0.083 与 0.068 ns，低于“最短”的 t_inf，比同节的 20 ns 和 2 ns 短约 240 与 29 倍；改取 |V_set| 则时间随电压变长。取倒数 exp(V_α/|V_set|)，即与式 (5)、(11) 一致的 Merz 形式，得 18 ns 和 1.35 ns。式 (6) 的分式应是印反了。

## 依据

- [Polarization Switching Kinetics in Thin Ferroelectric HZO Films](https://doi.org/10.3390/nano12234126)
- [原投稿 #579](https://github.com/Ephemeral6/OpenSciLang/pull/579) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ferro-65c0749c1367/merz-sign.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
