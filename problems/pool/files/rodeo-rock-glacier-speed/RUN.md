# 如何复算 2023–24 年 Rodeo 岩石冰川速度排名

本目录提供派生表、转录、复算脚本、结构化命题和方法说明。所有脚本离线运行。输入文件路径用相对文件名示例表示，可将命令中的路径换成原件所在位置。复算会在脚本目录重写同名结果表，建议将附件复制到空目录。请使用普通 Python 模式。`-B` 避免产生字节码文件，`-O` 会关闭部分校验，因此勿加。

## 只用附件

在附件目录运行以下命令。已用 Python 3.12.3 测试，不用第三方包。

```text
python -B recheck.py
python -B subsets.py
python -B audit.py
```

`recheck.py` 从 `cohort.csv`、`s2.csv`、`t7.csv`、`s5.csv`、`rank.csv`、`audit.csv`、`threshold.csv` 与 `scale.csv` 复算样本、印刷对照、排名、读图与尺度界，写出 `results.csv`。`audit.py` 用十进制数复算 `t5.csv`、`s2.csv`、`t7.csv`，可分别指定 `residuals` 或 `speeds`。该层只检查附件中保留的数据和汇总，不能替代从 TIFF 重新画掩膜。请参见 `residuals.md` 了解完整残差统计与替代口径。

`subsets.py` 按表 5 的选例和 DBF 面积分别排名，计算表 4 条件名单、图读差异和检出限可行性。`claim.json` 给出 46 个边界比较和 9 个对照。`recheck.py` 会将 46 个算例输入与 `rank.csv` 中的完整端点逐一连接。在 OpenSciLang 仓库根目录另可运行 `python tools/hub.py replay rodeo-rock-glacier-speed --auto-mutate --strict`。布尔算式为 `a - da > b + db`，依次比较候选速度下界与对手上界。正反对照包含表 7 的 ID9 与 ID40 顺逆序、子组、ID15 与 ID11 的重叠界、端点相接与非法负余量。单独的表达式回放不读取栅格。

预期输出包含以下结果。

```text
All file counts [51, 61, 57, 57] rock [48, 58, 54, 54] four periods 50 exclude [79, 80, 81] S2 47
Boundary: leader min 1.1733763217926025 rival 11 max 1.059298038482666 gap 0.11407828330993652
Scale estimates 15792 minimum gap 0.08018948937742376
PASS: 47-object cross-check. See results.csv for individual results.
```

## 从公开原件复算

`inputs.csv` 给出 51 个输入的建议相对文件名、字节数、SHA-256 和公开来源链接。前四项为[期刊 PDF](https://tc.copernicus.org/articles/20/2257/2026/tc-20-2257-2026.pdf)、[补充 PDF](https://tc.copernicus.org/articles/20/2257/2026/tc-20-2257-2026-supplement.pdf)、[PANGAEA 制表符清单](https://doi.pangaea.de/10.1594/PANGAEA.988303?format=textfile)、[边界 ZIP](https://download.pangaea.de/dataset/988303/files/IANIGLA_Inventory_OBJECTID_final.zip)。另 47 个链接分别对应水平速度产品，总载荷 596,680 字节。逐个以 `Binary` 的文件名置于 `speed/`，不必取得整个 PANGAEA 归档。举例为 [ID9](https://download.pangaea.de/dataset/988303/files/movement_rate_results_poly9_first_image_time_2023_clipped.tif)、[ID11](https://download.pangaea.de/dataset/988303/files/movement_rate_results_poly11_first_image_time_2023_clipped.tif)、[ID15](https://download.pangaea.de/dataset/988303/files/movement_rate_results_poly15_first_image_time_2023_clipped.tif) 和 [ID40](https://download.pangaea.de/dataset/988303/files/movement_rate_results_poly40_first_image_time_2023_clipped.tif)。空间复算只读已有缓存，未重新下载 TIFF。按原文件名及字节保存输入。表头后的 1,222 个文件名中，ID4、5、9、11、15、40、56 对应清单原文第 1059、1063、1079、1084、1100、1189、1247 行。PANGAEA 发布日期为 2026 年 4 月 17 日。

**先验原件。** 先运行 `python -B verify_inputs.py .`。若前四个原件在另一目录，将句点替换为该目录。若 TIFF 另存，追加 `--speed-dir` 和 TIFF 的目录。该命令对全部 51 个输入逐个查验长度、SHA-256 和 S2 名单。此次输出为 `51/51 exact SHA-256`。若后续来源更新或下载时换行变化，应先核查指纹差异。脚本本身不联网。

**论文、图与清单。** `sources.py` 只解析上述两个确切版本的 PDF 对象，逐格比对手录值，核对 5 组实线与虚线，提取图 S5 的 ID11。`profile_s5.py` 根据面板位置取目标期实线，生成 `s5.csv`。这两条命令仅用标准库。

```text
python -B sources.py both stam-2026.pdf stam-2026s.pdf --catalog pan988303.tab --inventory IANIGLA_Inventory_OBJECTID_final.zip
python -B profile_s5.py stam-2026s.pdf
```

- 印刷版第 2264、2265、2266 页为 PDF 第 8、9、10 页，对象 196、204、210。`sources.py` 直接从第 196 号对象核对表 4 的四组 HVe、LoD 和 n，表 4 的数值只用作对照。补充第 13 页为 PDF 第 14 页，对象 107。图 S5 从补充 PDF 第 6、7 页的原生 RGB 对象 79、83 直接取色（825×977、825×516），无缩放。左上角零基，x 向右、y 向下。在各面板第三时段中部查找连续 15 个同色像素，排除短虚线与上部质量条。`s5.csv` 的 y2、y0 是速度 2 和 0 的网格线，yv 是实线的行中心。估读值 2(y0−yv)/(y0−y2)。上下界分子距离各减、加 3，分母距离各加、减 3，速度下界不小于零。靠近基线的线段不能用来判别微小正数与零。
- ID11 的 LoD 与速度由 `sources.py` 在 x=372 复查（虚线灰度 169，实线黑色），`profile_s5.py` 在同一段 x=376 比对速度。以 B=y0−yL，A=y0−yv，比值为 A/B。宽松界 (A−3)/(B+3) 忽略共同原点。放宽至 ±2 像素并利用共同原点时，比值随 y0 增大而减小，因为 yv<yL。取 y0、yv 各加 2，yL 减 2，得 A/(B+4)。两种界均只用于读图敏感性。
- 图读还检查其他时期表 7 的个体速度和 §4.3 的 ID23。2024–25 年 ID16 没有检出完整实线，保留未检出提示，不补零。目标期 47 个面板全部通过。图读表中的四个年份均指起始年。
- 单独视觉核对可用 Poppler，例如 `pdftoppm -f 14 -l 14 -r 195 -png stam-2026s.pdf s2`。图读脚本使用嵌入图的原生像素，非该命令的输出坐标。

**第二种读图及表 4 的条件名单。** 重做这一层需要 Poppler 的 pdftoppm、NumPy 和 Pillow。测试时使用独立的渲染目录。将下面最后一条命令的句点指向同一渲染目录即可。图片仅供本地量读，不加入附件。

```text
pdftoppm -f 6 -l 7 -r 170 -png stam-2026s.pdf s
python -B limits.py stam-2026s.pdf .
```

`limits.py` 将两种读图结果保存至 `limits.csv`。目标期有 47 行，另留 12 行表 7 控制和 ID23 的第二期一行。原生图在各段中央 23 列查找 RGB 三通道均为 169 的水平虚线，要求恰有一行 6–17 个灰色像素且沿 x 至少四次灰与非灰切换。ID16 没有可靠的原生虚线。170 dpi 图按行另定 0、2 刻度，在目标段检测实线暗度峰和虚线亮度变化峰，以各自局部权重求中心。ID1、8、16 的虚线无法可靠分辨，留空。两法都是同一幅图的量读，不能当作两次独立观测。四期表 7 的 16 对校准值中，170 dpi 法速度、LoD 最大绝对偏差分别为 0.04338、0.01933 m/年，ID5 和 ID9 的四期速度偏差都同号。临界点受系统偏差的影响不能排除。算法只对列出的 PDF 版面测试。

固定 A、候选集为全部 47 项，每个对象需满足 V>L≥0。若表 4 的 28 为筛后数，则唯一候选是 A 的 28 个正中位数对象。ID 依次为 1、2、3、4、5、6、7、8、9、11、12、15、18、20、21、22、23、24、26、37、39、40、41、42、45、50、52、56。用 ID13 替掉 ID39，人数与速度中位数都保持不变，却不满足正速度条件。该反例检验仅靠汇总量推名单的局限。

对这 28 项，各可读 L 的容差区间与 [0,V) 相交，再将表 7 四个 L 固定在印刷中心值。若交集非空，取区间中点构造一个可行值，检查严格小于 V 及组中位数。给两种读法相同的 ±0.020 m/年扰动时，ID56 的原生读数 0.746988 减 0.020 仍高于 A 的 0.726484。改为 ±0.021，ID56 可取 0.726236，全组中位数 0.169027。该容差刻意跨越最困难一项的约 0.020504 差值，未估计概率误差。把另外 19 个零速度对象配上任何非负 L 均不能使其入选。未知表 4 中的 L 是否就在筛后集合汇总，此处只检验该假设。

**空间计算。** 运行 `audit_stdlib.py` 即可用标准库从原 TIFF 重算两种主要口径。完整四种口径另需 NumPy 1.26.4、带 libtiff 的 Pillow 10.2.0、Shapely 2.0.6（均为本次测试版本）。下列命令顺序执行。可在每条空间计算命令最后添加 `--speed-dir` 和已有 TIFF 目录。脚本只读该目录，输出均在脚本旁。

```text
python -B analyze.py pan988303.tab IANIGLA_Inventory_OBJECTID_final.zip
python -B audit_stdlib.py IANIGLA_Inventory_OBJECTID_final.zip
python -B threshold.py IANIGLA_Inventory_OBJECTID_final.zip
python -B scale.py IANIGLA_Inventory_OBJECTID_final.zip
python -B recheck.py
python -B subsets.py
```

1. `analyze.py` 检查四期清单以及 DBF、SHP 按记录号配对的地貌类型与面积，输出 `cohort.csv` 和 `rank.csv`。投影使用 [Krüger 六阶公式](https://proj.org/en/stable/operations/projections/tmerc.html)，地带 19S。影像按 Float32 读入，统计时用双精度。5 m 方格左上角为 (west+5c, north−5r)，中心再加 (2.5,−2.5) m。ID52 的首四点 A、A、B、A 形成长度低于一微米的折返，主程序在内存中从第 4 点起构面，并与 GEOS make_valid 的掩膜和面积对照。标准库实现保留原顺序。未更改边界文件。
2. `audit_stdlib.py` 自行解码 TIFF LZW、以子午线积分和近中央经线展开投影、按扫描线和线段相交重算，写 `audit.csv`。若 `rank.csv` 存在，比较哈希、相交和中心两种计数、零值数及中位数。该读取器只适用于所列单波段、分条、无预测器的 TIFF。主程序的 2×2 已知矩形几何对照、1,053 组边缘子集界检验与此解码核对均通过。
3. `threshold.py` 生成 `threshold.csv`。对 A、C 及四个表列样例分别比较保留所有有限值、只取正值、逐像元严格高于表列 L，另在 L±0.005 处检查阈值敏感性。未重建原始匹配器的阈值处理。表 4 的筛选可能针对对象层面。
4. `scale.py` 基于 A 和 C，在每幅裁剪图自身左上角取原点。每个原格 (r,c) 映至 (floor((r+dr)/k),floor((c+dc)/k))，k=2、4、8，两个偏移各取 0 至 k−1。忽略无有效格的块，不向面外插值。按有效原格数重复每块均值或中位数，再取通常中位数。包含零的合成对照与 94 组 k=1 恒等检验通过。`scale.csv` 记录每对象、掩膜、尺度和算法的范围、取界偏移及原点值。`recheck.py` 逐方案以各对象独立取起点的最不利组合判首位。最好名次为 1 加其他对象下界大于本对象上界的个数，最差名次则反向取界。这里的变化包括聚合与采样起点，不对应真实传感器改变。
5. 若只查旧稿差别，可另取 `legacy-0293bd5ad897` 的[原附件](../legacy-0293bd5ad897/original.json)，运行 `python -B legacy_check.py original.json pan988303.tab IANIGLA_Inventory_OBJECTID_final.zip`。脚本只读文字和数字，不执行旧记录代码。旧附件 SHA-256 为 `77b9cc7cb608d99c58cf74423eafbb37ad109ebda46cfcc5a7b6dc74e19bcebb`。旧稿只对照本文涉及的水平速度、面积、样本与质量统计，未审查其余判断。

## 字段、来源与许可

`results.csv` 依相交规则排序。A、C、F、W 分别指相交、中心、整格、重叠面积加权。空白印刷速度或检出限表示未列入表 7。`rank.csv` 的 `center`、`touched`、`full`、`overlap` 与上面四列对应，`positive` 为剔除零的反例。`boundary_low/high` 的权重变化只施加于边缘格。`vertical_pair_tiles` 为垂直产品文件名线索，不能指定水平追踪的影像分幅。表 1 同分幅相差 364、364、389 d，任意首末分幅组合为 357–390 d。清单已经年化，`hypothetical_*` 和 `recheck.py` 的日期换算仅检验误作未年化位移的反事实情况。相关系数、比值无量纲，速度和 LoD 为 m/年，几何面积为 m²，DBF 的 `Area_km2` 原单位是 km²。

- Melanie Stammler、Jan Henrik Blöthe、Diego Cusicanqui、Simon Ebert、Rainer Bell、Xavier Bodin、Lothar Schrott（2026），[Glacial decline next to stable permafrost in the Dry Andes? Vertical glacier surface changes and rock glacier kinematics based on Pléiades imagery (Rodeo basin, 2019–2025)](https://doi.org/10.5194/tc-20-2257-2026)，The Cryosphere 20，2257–2277 及[补充材料](https://doi.org/10.5194/tc-20-2257-2026-supplement)。`s2.csv`、`t5.csv` 转录数值与对象标签，`t7.csv` 转录 HCh 和 LoD 正幅，未转录面积行。`s5.csv` 是补图量读估计。
- 同作者（2026），[Pléiades imagery based digital elevation models and quantified surface change for (debris-covered) glaciers and rock glaciers in the Dry Andes of Argentina (30ºS, 69ºW, 2019, 2022, 2023, 2024, 2025)](https://doi.org/10.1594/PANGAEA.988303)，PANGAEA，边界来源 IANIGLA-CONICET（2018）。本附件对公开数据进行筛选、重排、汇总和压力测试。采用的论文数字与归档数据按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名，第三方材料保留原有权利。未附商业原图、PDF 页面或原 TIFF。
- 计算脚本与派生表由同一账号下的团队使用 GPT-6.3 Astra (Codex, gpt-6.3-astra) 完成，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。`analyze.py` 和 `audit_stdlib.py` 来自同组空间计算，适配了只读输入目录参数。`limits.py` 的 170 dpi 提取来自同组审阅，另行实现原生虚线读取与两路比较。没有复制旧稿程序。
