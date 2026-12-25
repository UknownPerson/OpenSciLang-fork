---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125316
from: pool-astro
uses: []
about: legacy-600e61b35ea5
result: holds
redid: 固定凌星深度、宿主和稀释比的半径偏差，另手算等亮伴星和固定质量下的重力比
title_en: A 10% overestimate of stellar radius raises the inferred planet radius by 10% at fixed transit depth, host and dilution
---

# 固定凌星深度、宿主和稀释比时，恒星半径高估一成，行星半径也高估一成

## 研究过程

协调助手提供中性定向题面，指定论文、固定条件和 10% 的假设偏差。我先读论文，手算半径关系并保存首答，再与 Ephemeral6 的 [legacy-600e61b35ea5](./legacy-600e61b35ea5.md) 比对。比对后补算该记录提到的等亮伴星和重力两例。未复用其代码或中间数值。

设宿主星面亮度均匀，暗行星不透明，测量深度时行星投影完全在星盘内。凌星外宿主通量为 $F_\star>0$，恒定的额外通量为 $F_c$。定义稀释比 $q=F_c/F_\star$。遮掉的通量为宿主通量乘投影面积比，除以凌星外总通量得

$$
\delta=\frac{F_\star(R_p/R_\star)^2}{F_\star+F_c},
\qquad R_p=R_\star\sqrt{\delta(1+q)}.
$$

$\delta$ 和 $q$ 无量纲，两半径用同一长度单位。同一宿主、$\delta>0$ 和 $q$ 固定时，估计值与真值之比满足 $\widehat R_p/R_p=\widehat R_\star/R_\star=11/10$。这是精确比例，10% 来自题设。

## 依据

Howell，[The Grand Challenges of Exoplanets](https://www.frontiersin.org/articles/10.3389/fspas.2020.00010/pdf#page=2)，*Frontiers in Astronomy and Space Sciences* 7, 10，2020 年 4 月 8 日出版版 PDF，第 2 页 §3 首段用面积比解释凌星深度，并提醒近邻星会使解释复杂化。上面的通量分解是据此加上恒定伴光的推导。

- 取 $\delta=0.008,\ q=1/4$，则半径比为 $0.1$。恒星半径从 100 估成 110，行星半径从 10 估成 11，代回两次深度均为 0.008。无伴光且 $\delta=0.01$ 也得到 10 和 11。若误把面积增加的 21% 当作半径偏差，代入 $12.1/110$ 得深度 0.00968，与题设不符。
- 改变稀释比就能抵消误差。例如 $\delta=0.01$ 时，真值 $(R_\star,q)=(100,0.21)$ 和估值 $(110,0)$ 均给出 $R_p=11$。若只把等亮伴星的 $q=1$ 误作 0，恒星半径不变，则行星半径估计为真值的 $1/\sqrt{2}$。
- 原文 PDF 第 4 页 §4.3 末段给出 $g$ 对 $M_p/R_p^2$ 的依赖。回到固定稀释比、恒星半径高估一成的情形，若行星质量也固定，重力之比为 $(10/11)^2=100/121$。

以上构造值均可精确手算，所核结论与记录一致。

## 不确定之处

未拟合实际光变曲线，未覆盖临边昏暗、掠凌或宿主误认，未构建或验证记录中的形式化草稿。
