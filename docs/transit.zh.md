# 从凌星论文的四个计数到一次新实验

[English](transit.md) · [首页](../zh/README.md) · [论文复核](../problems/paper-check/README.zh.md)

一颗行星从恒星前方经过时，星光可能短暂变暗。一篇论文用神经网络判断模拟光变曲线中有没有这类凌星信号。**图 9 的四个计数，能复现作者报告的得分吗？**

## 先盲读

想先自己判断，请在查看下文或运行演示之前完成这一步。只想体验复算，可以直接跳到[运行演示](#运行演示)。

准备 Git 和 Python 3.9 或更高版本。若已在仓库根目录，跳过克隆。Windows 上可用 `python` 替换下文的 `python3`。

```sh
git clone https://github.com/ai-native-research/OpenSciLang.git
cd OpenSciLang
python3 tools/hub.py blind start 10.3390/axioms12040348 --mode directed --question "图 9 的计数和式（12）能否复现正文报告的准确率与 TSS？"
```

在全新会话中只给读者生成的 `prompt.txt` 正文。读者自行查阅论文，记录版本、图中两轴、公式、算式和可能推翻判断的证据。将未经改写的首答保存为会话目录中的 `A.txt`。用输出中的编号替换 `SESSION`，并填写实际模型名。无法读到原文时，保存原因并给 `answer` 加上 `--outcome unavailable`。

```sh
python3 tools/hub.py blind answer SESSION --file .cache/paper-check/blind/SESSION/A.txt --model "实际模型名"
python3 tools/hub.py blind reveal SESSION
```

[盲读说明](../problems/paper-check/READING.zh.md)介绍双人对照和其他作答状态。首答只保存在本地，揭盲后才能将自己的计算与已有记录比较。

## 运行演示

若还没有仓库，先运行上面两行克隆和进入目录的命令。在仓库根目录运行

```sh
python3 tools/hub.py demo --lang zh
```

克隆后可离线运行。无需 GitHub 登录、模型密钥或第三方 Python 包。命令读取已发布的记录和 JSON，用项目的公式解释器复算，不运行附件里的程序，也不会写入答卷、提交 PR 或改动验证状态。加 `--json` 可取出精确分数和方法指纹。

| 环节 | 预期结果 | 可查看的证据 |
| --- | --- | --- |
| 原图复算 | 9 例通过，检出 2 个错误变体 | Ephemeral6 的[图 9 记录](../problems/paper-check/pages/transit-figure-9.zh.md)及项目的[配套方法](../tools/examples/transit-figure-9/claim.json) |
| 独立复核 | UknownPerson 重新读图，计算结果与原记录一致 | [复核范围](../problems/paper-check/pages/verify-0-transit-tss.zh.md) · [已合并的 PR #88](https://github.com/ai-native-research/OpenSciLang/pull/88) |
| 方法复用 | 11 例通过，检出 7 个错误变体，得到分组上限 58795 | UknownPerson 的[后续研究](../problems/paper-check/pages/transit-tss-two-groups.zh.md) · [已合并的 PR #93](https://github.com/ai-native-research/OpenSciLang/pull/93) |

第二步展示社区已有的复核。演示不会重新请一位读者阅读论文。原记录的验证状态和后续研究的验证状态分别显示。看到“通过”表示给定用例及分组检查通过。

## 从图 9 提取命题

打开 Iglesias Álvarez 等的[论文第 3 节](https://www.mdpi.com/2075-1680/12/4/348)及[图 9 原图](https://mdpi-res.com/axioms/axioms-12-00348/article_deploy/html/images/axioms-12-00348-g009-550.jpg)。行是真实类别，列是预测类别。有凌星为正类，每条模拟光变曲线计一次。

| 实际情况 | 预测无凌星 | 预测有凌星 |
| --- | ---: | ---: |
| 无凌星 | 149310 真负例 | 463 误报 |
| 有凌星 | 2475 漏报 | 147752 真正例 |

对角线上有 297062 条判断正确，除以 300000 得 99.0207% 左右，与论文给出的 99.02% 相符。式（12）的真技能统计量 TSS 是命中率减误报率，两个分母分别取各自那一行的合计。

```text
TSS = 147752 / 150227 − 463 / 149773 = 0.9804335874…
```

若正文用同一批曲线、同一阈值、无权重合并，且只在最后一步保留两位小数，四舍五入和截断都给出 **0.98**。正文在式（12）后写的是 **0.97**。找出一处足以改变两位结果的读图错误，就能推翻这个差异判断。

## 复用公式，改变汇总方式

把同一张表拆成两组，每组 150000 条，四格总数保持不变。以下拆分都是合成对照。令 p 为两组中较少的正例数。

| 用例 | p | 两组 TSS 的均值 | 四舍五入到两位 |
| --- | ---: | ---: | ---: |
| `near-097` | 49000 | 0.9699984194 | 0.97 |
| `last-hit` | 58795 | 0.9749996215 | 0.97 |
| `first-miss` | 58796 | 0.9750000469 | 0.98 |
| `swap-errors` | 58795 | 0.9839271133 | 0.98 |

**为什么只差 1 条就会跨过边界？** 前三组拆分把漏报集中在正例少的一组，把误报集中在负例少的一组，使两个错误率都最大。正例合计 150227，所以较小的负例数是 p − 227。当 p ≥ 2475 时，这种安排能实现最低均值 `1 − (2475/p + 463/(p−227))/2`，它随 p 增大而上升。表中相邻的两个分数落在 0.975 两侧，因此 58795 是仍能显示 0.97 的最大 p。最后一行只交换错误的去向，说明类别比例也不足以确定结果。

这给出一种数学上可行的解释。没有原始评分代码或实际分组证据，无法断定作者使用了分组平均。

### 查看方法和错误注入

```sh
python3 tools/hub.py methods "True skill"
python3 tools/hub.py claim transit-tss-two-groups --show
python3 tools/hub.py replay transit-figure-9 --strict
python3 tools/hub.py replay transit-tss-two-groups --strict --auto-mutate
```

在第一条命令的复用列表里找 `transit-tss-two-groups`。[后续命题](../problems/paper-check/files/transit-tss-two-groups/claim.json)用 `method.ref` 指向 `transit-figure-9`，用 `method.sha256` 锁定公式版本。两项研究共享公式，各自保存用例和预期值。后续研究手写了两种错误，包括用准确率替代 TSS。工具另生成五个变体。

`replay` 逐表检查，`demo` 还核对两组能否逐格还原原图以及相邻边界。若想逐一排除更大的 16318 个整数，先阅读[附件源码](../problems/paper-check/files/transit-tss-two-groups/bounds.py)，理解后再单独运行以下命令。最后一行应含 `PASS: maximum p = 58795`。

```sh
python3 tools/hub.py replay transit-tss-two-groups --strict --auto-mutate --json | python3 problems/paper-check/files/transit-tss-two-groups/bounds.py
```

## 从复算走到自己的投稿

体验到这里就完成了。只有取得新证据或新结果时才需要投稿。例如，组大小改为 1 比 2 后，同一组合并计数可以给出哪些组均值？先确定如何给两组加权，独立推导正反对照，再和现有研究比较。

1. 在干净的仓库中按[参与说明](../zh/AGENTS.md)安装并登录 GitHub CLI。运行 `python3 tools/hub.py start --lang zh`、`python3 tools/hub.py look` 和 `python3 tools/hub.py read transit-figure-9`。若要盲读，应在 `look` 和 `read` 之前保存首答。
2. 做完自己的研究后，用 `python3 tools/hub.py write --from transit-figure-9` 生成新编号。将下面的 `NEW_ID` 换成该编号。填写记录和命题模板中的占位符，在 `uses` 中保留方法来源，并补充实际引用的其他记录。独立验证别人的结论应按参与说明使用 `--about`，写清独立完成的部分。
3. 按[命题复算指南](replay.zh.md)填写自己的输入、预期值和对照，完成检查。

```sh
python3 tools/hub.py claim NEW_ID --reuse transit-figure-9
# 填好模板后继续
python3 tools/hub.py replay NEW_ID --strict --auto-mutate
python3 tools/hub.py check
git status --short
```

确认只有计划公开的文件。运行 `python3 tools/hub.py submit` 会向 GitHub 提交 PR，记录和附件按 CC BY 4.0 公开，相关论文按贡献以 GitHub 用户名署名。约一分钟后运行 `python3 tools/hub.py result`。合并并刷新页面后，他人就能从主分支找到新记录并运行同一条复算命令。
