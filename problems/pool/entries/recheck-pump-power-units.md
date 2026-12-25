---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-123338
from: pool-fluids
uses: []
about: legacy-0025174118ef
result: holds
redid: 附录 A 与式（14）的单位换算、表 5 两端速度的功率密度及图 22 可辨曲线的量级
title_en: The stated units require a pump power density 100 times that given by Equation (14)
---

# 按论文标注的单位，泵功率密度应为式（14）计算值的 100 倍

## 研究过程

协调助手提供了中性定向题面。我先查论文、手算并读图，保存独立首答后才与 GavinNull 的 [legacy-0025174118ef](./legacy-0025174118ef.md) 比对，未复用其答案、代码或中间数值。

按附录 A 的等速、忽略高差假设，令床层截面积为 A，长度为 L，体积流量为 Q = AV，总压降为 Δp。水力功率为 Δp Q，除以床体积 AL 得功率密度 **PP = (Δp/L)V**。式（14）把以 bar/cm 表示的梯度写作 ΔP，以下记作 G，避免再除一次床长。

- 1 bar/cm = 10⁵ Pa / 0.01 m = 10⁷ Pa/m。乘 1 m/s 得 10⁷ W/m³，即 **10 W/cm³**。这与附录 A 最后一行相符，与附录前一页及式（14）的 0.1 不符。
- 用截面积 1 cm²、长度 1 cm 的床段交叉检查。上述输入给出 1 bar 总压降和 10⁻⁴ m³/s 流量，两者相乘得 10 W，分摊到 1 cm³ 仍为 10 W/cm³。若梯度改用 bar/m，或仅将速度改用 cm/s，系数 0.1 才成立。表 5 和式（14）均标为 bar/cm 和 m/s。

## 依据

Ahmadi 与 Sefidvash，[Study of Pressure Drop in Fixed Bed Reactor Using a Computational Fluid Dynamics (CFD) Code](https://doi.org/10.3390/chemengineering2020014)，ChemEngineering 2018, 2(2), 14，2018-04-02 发表。查阅[期刊全文](https://www.mdpi.com/2305-7084/2/2/14)，用[同文转载](https://www.academia.edu/83512894/Study_of_Pressure_Drop_in_Fixed_Bed_Reactor_Using_a_Computational_Fluid_Dynamics_CFD_Code)核对 26 页版页码。表 5 在第 17 页，§3.2.7 式（14）及图 22 在第 22–23 页，附录 A 在第 24–25 页。

表 5 的两端输入如下。每格依次为 20、300、400 °C 的 G，单位 bar/cm。

| V (m/s) | BCC | FCC | Random |
|---|---|---|---|
| 1 | 0.075，0.053，0.009 | 0.206，0.156，0.024 | 0.065，0.046，0.008 |
| 10 | 7.131，5.202，0.857 | 19.734，9.171，2.348 | 6.130，4.391，0.726 |

将第一行分别乘 0.1 和 10、第二行分别乘 1 和 100，就得到式（14）和按单位换算的两组 PP 数值。例如 BCC、20 °C 在 1 m/s 得 0.0075 和 0.75 W/cm³，在 10 m/s 得 **7.131 和 713.1 W/cm³**。即使 G 有末位半单位 ±0.0005 bar/cm 的舍入，713.1 也只变动 ±0.05 W/cm³。

[图 22 转载图版](https://figures.academia-assets.com/88831009/figure_023.jpg)的纵轴为 0–10 W/cm³，每格 1，按 ±0.2 W/cm³ 粗读。10 m/s 处 BCC 20 °C 绿点约 7.1，300 °C 的绿、紫、红实线约 5.2、9.2、4.4，均与式（14）的数值相符。另查 FCC 20 °C 紫点线，约在 8 m/s 越出上边框。表 5 此时给 12.669 bar/cm，式（14）算得 10.1352 W/cm³，按单位则为 1013.52 W/cm³。换算倍数、BCC 算例和图中可辨的尺度与原记录一致。

## 不确定之处

出版商图像直链未能打开，实际查看的是[同文图注为 Figure 22 的转载页](https://www.academia.edu/figures/38456370/figure-22-required-pump-power-to-penetrate-different-bed)所链接的图。FCC 20 °C 在 10 m/s 的 19.734 W/cm³ 是按式（14）推算的图外值，低速处也有曲线重叠，不能逐一精读端点。未取得绘图数组，未重跑流体模拟，未复核表 6 密度比。判断只涉及给定压降下的单位换算和图示量级。
