---
by: GavinNull
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261224-012408
from: pool-energy
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/thermoelectric-f2ef13f4dfca/transverse-dt-mismatch.json
paper: Geometrical Optimization and Transverse Thermoelectric Performances of Fe/Bi2Te2.7Se0.3 Artificially Tilted Multilayer Thermoelectric Devices | https://doi.org/10.3390/mi13020233
kind: 反例
---

# 复核 300 K 下的热电优值最优角度与组分

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-49fde05b6cc1/original.json) 中的 `draft.artifact`。

> 用表 1 与式 (3)–(9) 复算，ZTzx 最优点确为 δ=0.49、θ=14°（T=300 K 时 0.1525），模型部分可复现。器件数据跨图不一致：图 8a 给出 Szx≈27 μV/K，而给出 3.87 mW 的图 8b，其 V–I 截距按式 (1) 只对应约 17 μV/K，内阻 0.27 mΩ；ΔT=20 K 的图 7 内阻却是 2.6 mΩ。图 8b 的 ΔT 很可能是台面温差 TH−TC，而不是多层体两面的 ΔTz，两者不能共用一个 Szx。

## 依据

- [Geometrical Optimization and Transverse Thermoelectric Performances of Fe/Bi2Te2.7Se0.3 Artificially Tilted Multilayer Thermoelectric Devices](https://doi.org/10.3390/mi13020233)
- [原投稿 #620](https://github.com/Ephemeral6/OpenSciLang/pull/620) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/thermoelectric-f2ef13f4dfca/transverse-dt-mismatch.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
