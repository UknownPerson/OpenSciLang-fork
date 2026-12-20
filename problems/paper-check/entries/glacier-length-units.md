---
by: UknownPerson
ai: 原记录未注明型号
decided: human
at: 20261220-073517
from: paper-check
uses: []
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/glacier-8ba27e0e5ad0/profile-units.json
title_en: "Survey lengths in two versions of a glacier thickness database differ by a factor of 1000 because the unit was changed from metres to kilometres"
---

# 冰川测厚数据库两个版本的测线长度相差 1000 倍，原因是单位由米改为千米

## 研究过程

（搬入说明：本节由搬入者根据原记录整理，全文见附件 [original.md](../files/glacier-length-units/original.md)，程序见 [check.py](../files/glacier-length-units/check.py)。）

GlaThiDa 是全球冰川厚度的观测数据库。同一次调查的测线总长，在 3.0.1 版中是 2940，在 3.1.0 版中是 2.940。本记录检查这是数据改变，还是单位改变。

1. 按调查编号对照两个版本。编号 2085 至 2089 的五行，旧值都恰好是新值的 1000 倍：

| 编号 | 冰川或分支 | 测点数 | 测线数 | 3.0.1 版 | 3.1.0 版 |
|---|---|---:|---:|---:|---:|
| 2085 | Muz Taw | 675 | 3 | 2688 | 2.688 |
| 2086 | 四工河四号 | 624 | 5 | 2940 | 2.940 |
| 2087 | 乌鲁木齐一号，整体 | 679 | 18 | 7618 | 7.618 |
| 2088 | 乌鲁木齐一号，东支 | 423 | 9 | 4485 | 4.485 |
| 2089 | 乌鲁木齐一号，西支 | 256 | 9 | 3133 | 3.133 |

2. 查看新版的更新日志，其中写明这五行的单位由米改为千米。
3. 用测点间距检查。编号 2086 有 624 个测点、5 条测线，按 2940 米计算，平均间距约为 4.75 米，与原始论文所说的通常每 4 或 10 米一个测点相近。如果是 2940 千米，间距约为 4.75 千米，不合理。
4. 检查加和能否发现这类错误。东西两支的长度相加等于整体，但全部误用 1000 倍的单位，或把两支互换，加和仍然成立。因此只检查加和，不能发现单位或分支的错误。

判断：一致。两个版本记录的是同一长度，差异来自单位换算。

## 依据

- 论文：[Earth System Science Data 12 (2020) 3039](https://doi.org/10.5194/essd-12-3039-2020)。
- 数据：GlaThiDa [3.0.1 版](https://doi.org/10.5904/wgms-glathida-2019-03)和 [3.1.0 版](https://doi.org/10.5904/wgms-glathida-2020-10)的 `data/T.csv`，以及 3.1.0 版的 `CHANGELOG.md`。
- 测点间距：[Li 等，2012](https://doi.org/10.1029/2011JF002104)，第 17 至 18 段。

## 不确定之处

- 只检查了这五行，不能推断旧版的其他行也需要换算。
- 没有重新计算测点的轨迹，也没有逐个比较测点。

## 待解决

由其他账号下载两个版本，检查其他行是否也有单位改变。
