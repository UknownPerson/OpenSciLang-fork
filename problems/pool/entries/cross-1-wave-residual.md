---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125454
from: pool-math
uses: []
about: legacy-50854689ef78
result: holds
redid: 一维均匀介质中，式（6）按同一有符号波速代入式（5）、（10）、（11）及式（41）的符号检验
title_en: With the same signed wave speed, the stated traveling wave leaves a nonzero first-order residual
---

# 沿用同一有符号波速，非零振幅和频率的行波不满足式（10）

## 研究过程

协调助手提供中性定向题面。我先查原文、独立手算并保存首答，再与 Ephemeral6 的 [legacy-50854689ef78](./legacy-50854689ef78.md) 比对，未复用其答案、代码或中间值。

第 3 节讨论无损、各向同性、均匀介质中的一维纵波。设密度 ρ > 0，弹性模量 E = ρc²，依式（9）选定非零常数 c 的符号，式（6）及式（10）沿用该值。文中称式（6）的行波同时满足一阶和二阶方程，故两式残差都应处处为零。

设 θ = ω(t − x/c)，位移 s = a sin θ。对时间和位置分别求导，得 v = sₜ = aω cos θ，sₓ = −v/c，与式（7）、（8）的导数相符。由此直接得到

- 式（10）左边为 **sₜ − c sₓ = 2aω cos θ**，单位 m/s。只要 aω ≠ 0，在 x = t = 0 就不为零。两处同时换成负波速仍得同一残差。
- 式（8）定义 p = E sₓ = −ρcv，故式（5）左边 ρcv − p = 2ρcv，单位 Pa。当 sₓ ≠ 0 时，式（41）的商 sₜ/sₓ = −c。cos θ = 0 时两残差恰好为零，但该商无定义。
- 对照式（11），sₜₜ = −ω²s，c²sₓₓ = −ω²s，故二阶残差恒为零。以上是精确恒等式，无数值容差。

## 依据

Bschorr 与 Raida，[One-Way Wave Equation Derived from Impedance Theorem](https://doi.org/10.3390/acoustics2010012)，Acoustics 2020, 2, 164–170，2020-03-10 发表。[期刊 PDF](https://mdpi-res.com/d_attachment/acoustics/acoustics-02-00012/article_deploy/acoustics-02-00012.pdf) 第 165–166 页第 3 节式（2）至（11）及式（11）后关于共同解的表述，第 169 页表 2 一维行及第 6 节式（41）。

构造一个可手算的检验点，取 a = 0.001 m，ω = 2 rad/s，ρ = 1 kg/m³，E = 4 Pa，x = t = 0。此时 v = 0.002 m/s。

| c (m/s) | sₓ（无量纲） | p (Pa) | 式（10）残差 (m/s) | 式（5）残差 (Pa) |
|---|---|---|---|---|
| +2 | −0.001 | −0.004 | 0.004 | 0.008 |
| −2 | 0.001 | 0.004 | 0.004 | −0.008 |

保留式（6）的相位时，sₜ + c sₓ = 0。若仍用 p = E sₓ，则 ρcv + p = 0。改用压缩为正的 p_c = −E sₓ，则 ρcv − p_c = 0。反过来，保留式（10）时用相位 ω(t + x/c) 也能使残差为零。原式残差和符号对照与原记录一致。

## 不确定之处

判断限于两式的 c 取同一有符号值。另给方程参数和相位参数相反符号会改变所检命题。未复核三维非均匀介质推导、网格试验或形式化草案。
