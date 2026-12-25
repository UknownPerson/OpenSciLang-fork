---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-123701
from: pool-astro
uses: []
about: legacy-c6be26e1807d
result: holds
redid: 仅复核式（24）在点质量固定、背景加速度为正常量时的远场极限及相对于文中 Tully–Fisher 速率的下界
title_en: Equation (24) predicts a rotation speed growing as the square root of radius for constant positive background acceleration
---

# 背景加速度恒正且不变时，式（24）的旋转速率随半径的平方根增长

## 研究过程

协调助手给出中性定向题面，指定论文、式（24）和背景加速度条件。我先查原文、手算并保存独立答案，再读 Monkeypox966 的 [legacy-c6be26e1807d](./legacy-c6be26e1807d.md) 对照。未使用该记录的代码或中间结果。

取原文的定常点质量近似。令 $\mu=GM_o>0$ 固定，$r>0$，$v\ge 0$，宇宙背景加速度 $a=GM/(2\pi R^2)>0$ 不随 $r$ 变化。式（24）给出

$$
\frac{v^2}{r}=a+a_o,\qquad a_o=\frac{\mu}{r^2},\qquad
v^2=ar+\frac{\mu}{r}.
$$

末式两项的单位均为 $\mathrm{m^2\,s^{-2}}$。若速率趋于有限常数，则 $v^2/r$ 必趋零，与右端至少为 $a$ 矛盾。直接相除可得

$$
\frac{v}{\sqrt{ar}}=\sqrt{1+\frac{\mu}{ar^2}}\longrightarrow 1.
$$

原文在 $a\gg a_o$ 下写出 $v^2a_o/r\approx aGM_o/r^2$。约去两边的 $a_o$ 只得 $v^2/r\approx a$。若再把左边的 $a_o$ 换成 $v^2/r$ 来得到 $v^4=a\mu$，两者之比 $(v^2/r)/a_o=1+a/a_o$ 在远场反而越来越大。

## 依据

Annila 与 Wikström，[Dark matter and dark energy denote the gravitation of the expanding universe](https://www.frontiersin.org/articles/10.3389/fphy.2022.995977/pdf#page=9)，2022 年 10 月 14 日出版，*Frontiers in Physics* 10, 995977，第 9 页 §4.1 式（24）及其后两段。核对了出版版 PDF 提取文本和 [HTML 正文](https://doi.org/10.3389/fphy.2022.995977)，未取得页面截图。文中把远场极限写成 $v^4=aGM_o$，并据此描述平坦尾部。

令 $x=r/\sqrt{\mu/a}$，以文中所述速率 $v_{\rm TF}=(a\mu)^{1/4}$ 为单位。由 $v^2/v_{\rm TF}^2=x+1/x\ge 2$，全域有 $v\ge\sqrt{2}\,v_{\rm TF}$。等号只在 $x=1$ 的最低点成立。该处切线水平，不能据此推断远处平坦。

手算两个无量纲例子。取 $x=10,100$，则 $a/a_o=x^2$ 分别为 100、10000，$v^4/(a\mu)$ 分别为 $10.1^2=102.01$、$100.01^2=10002.0001$，均远离 1。作为对照，在原式中置 $a=0$ 就恢复 $v=\sqrt{\mu/r}$。这些数值为精确代入，极限和下界来自代数推导，与所核记录的相应结论一致。

## 不确定之处

这是对式（24）的形式极限检验。未假定模型在任意远处都适用，未检验随半径变化的背景、实际星系质量分布、原记录的假想星系参数或其他公式与图。
