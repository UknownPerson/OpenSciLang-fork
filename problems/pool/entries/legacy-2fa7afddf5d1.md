---
by: Monkeypox966
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-175118
from: pool-classic
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/rattle-kepler-kernel.json
paper: J. Kepler · Harmonices Mundi | https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up
kind: 提案
---

# 开普勒第三定律的 Rattle 表述

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-2fa7afddf5d1/original.json) 中的 `draft.artifact`。

> 在独立内核子包 kernel/kepler/ 中完成开普勒谐和第三定律 T1²/a1³ = T2²/a2³（Featured #26, kepler-model）的 Rattle/AnTT 零公理形式化、实机编译验证与五组语义负对照。规格 specs/Lib.antt 直接在 native.Rat (ℚ) 中写出防作弊的精确有理定律 KeplerExactRat（T1²/a1³ ≡ T2²/a2³，不预先抄写交叉乘积）与双边相对容差 KeplerWithinTolRat（|K2 − K1| ≤ K1/200 = 0.50%，不抄写清分母常数 199/201）；proofs/Lib.antt 在零公理下证明严格正域下的交叉乘积与双边 abs 清分母等价、零输入空真拒斥、严格单调性（a1 &lt; a2 ↔ T1 &lt; T2）、对称性与三行星传递性、安全 u64 域界（T ≤ 3300, a ≤ 1900 ⇒ 201·T²·a³ ≤ 15,013,596,510,000,000,000 &lt; 2^64 − 1）及 75 位天王星—海王星 u64 回绕见证，并给出开普勒 1619 第 XI 条（27,9,8,4）、内行星、外行星、伽利略卫星及跨中心天体月球拒斥见证。

## 依据

- [J. Kepler · Harmonices Mundi](https://archive.org/details/ioanniskepplerih00kepl/page/n280/mode/2up)
- [原投稿 #316](https://github.com/Ephemeral6/OpenSciLang/pull/316) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/kepler-model/rattle-kepler-kernel.json)。原作者列出的 4 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
