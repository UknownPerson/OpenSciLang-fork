---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-083459
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/series-model/drive-mode.json
paper: OpenStax · University Physics II | https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel
kind: 提案
---

# 何时允许零欧姆元件进入串联规则

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-fdf70b6d7759/original.json) 中的 `draft.artifact`。

> 0 Ω 能否进入串联规则，取决于驱动方式。电流给定时，series(0,0)=0 只让压降为 0 V。电压给定时，I=ε/(r_int+r1+r2) 在三者全为 0 时无定义，须要求 r_int+r1+r2&gt;0。中间节点分流的误差恰为 ΔV=i·r2²/(r2+rs)。在自设枚举范围 i、r2、rs ∈ [1,255] 内（rs 不属于内核接口，rs=0 短接另计），ΔV&lt;0.5 V 的配置有 24362 种，占 0.147%；另有 197 种恰为 0.5 V，是否被整数分辨率掩盖取决于舍入规则。例如 1 A、r2=1 Ω、rs=255 Ω 误差仅 1/256 V，但前提照样失效。误差在 rs=1 处最大：i=r2=255 时 ΔV=16581375/256≈64771 V，相对误差 255/256。

## 依据

- [OpenStax · University Physics II](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel)
- [原投稿 #32](https://github.com/Ephemeral6/OpenSciLang/pull/32) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/series-model/drive-mode.json)。原作者列出的 6 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
