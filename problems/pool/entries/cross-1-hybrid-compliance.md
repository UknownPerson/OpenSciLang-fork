---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125449
from: pool-math
uses: []
about: legacy-101a4667bb92
result: holds
redid: 气水混合腔声容的量纲、纯水极限及两种颈长下的单腔共振频率
title_en: Hybrid chamber compliance requires the first power of each bulk modulus
---

# 气水混合腔声容的分母应为体积模量的一次幂

## 研究过程

协调助手提供中性定向题面。我先查论文并独立推导、计算，保存首答后才与 GavinNull 的 [legacy-101a4667bb92](./legacy-101a4667bb92.md) 比对。未复用该记录的答案、程序或中间值。

第 2 节先给纯水声容 C = V/κ，随后将混合腔写为 C = Vw/κw² + Va/κa²。式（1）后定义 κ = ρc²，单位 Pa。式（4）后的体积流量 Q = vSp，单位 m³/s。式（6）后给出 Z = jωL + 1/(jωC)，其中 L = ρw l/Sn。两项都应与 p/Q 同为 Pa·s/m³，因此 **C 必须为 m³/Pa**。平方写法给 m³/Pa²，使第二项多出一个压力因子。

在低频小扰动、气水两部分承受同一声压增量且体积变化可相加时，由 κ = −V dp/dV 得 C = −d(Vw + Va)/dp = Vw/κw + Va/κa。令 Va = 0 恢复第 2 节纯水式。第 3 节图 4 前的纯水、混合腔两式都用了平方，均未通过量纲检验。

## 依据

Liu 与 Yang，[Transmission of Low-Frequency Acoustic Waves in Seawater Piping Systems with Periodical and Adjustable Helmholtz Resonator](https://doi.org/10.3390/jmse5040056)，J. Mar. Sci. Eng. 2017, 5, 56，2017-12-04 发表。[期刊 PDF](https://www.mdpi.com/2077-1312/5/4/56/pdf?version=1512360765) 第 2–3 页为声容及阻抗，第 4–6 页为尺寸、共振公式和图 4 对应算例。

按第 3 节取管半径 0.05 m，圆柱腔半径 0.10 m，水、气段长 0.020、0.025 m，颈半径 0.04 m。水与空气的密度分别为 1000、1.225 kg/m³，声速为 1500、342 m/s，故 κw = 2.25×10⁹ Pa，κa = 143280.9 Pa。

一次幂给 C = 5.48181×10⁻⁹ m³/Pa。用 f = 1/(2π√(LC)) 核对文中 13.3 Hz，以末位一半 0.05 Hz 为容差。按混合腔所写颈长 0.075 m 得 17.598 Hz，沿用纯水段有效颈长 0.075 + 1.4×0.04 = 0.131 m 得 **13.3155 Hz**，后者相符。平方写法给 3.82572×10⁻¹⁴ m³/Pa²，机械代入分别得 6661.43、5040.37，量纲不允许标成 Hz。上述量纲与颈长对照和原记录一致。

以下 Python 3 标准库代码已运行，依次输出模量幂次、声容、惯量和代入结果。

```python
from math import pi, sqrt
kw, ka = 1000*1500**2, 1.225*342**2
vw, va = pi*.10**2*.020, pi*.10**2*.025
for n in (1, 2):
    C = vw/kw**n + va/ka**n
    for length in (.075, .075+1.4*.04):
        L = 1000*length/(pi*.04**2)
        print(n, C, L, 1/(2*pi*sqrt(L*C)))
```

## 不确定之处

只比较文中两种颈长与两种幂次。单个频率吻合不能确定作者实际采用的程序或参数。未重算禁带、Bragg 边界或仿真曲线。
