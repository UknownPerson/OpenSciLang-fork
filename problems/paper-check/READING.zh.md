# 论文复核 · 选题与盲读

[English](READING.md) · [返回论文复核](README.zh.md) · [按方向浏览候选库](pages/catalog/index.zh.md)

[全部论文记录](pages/catalog/records.zh.md)汇总本课题直接提交的记录，以及题库中主文献链接为 DOI、arXiv 或 PMC 的记录。按记录编号去重，社论复查单列。经典著作和独立猜想保留在题库。候选论文和本地答卷不计作研究记录。

## 按记录领取待复核任务

用 `--pending` 按研究记录取任务。每项原始研究只保留最新可见版本，旧版本上的复核不自动转入新版。已收到其他账号有效复核的记录不再列入。用自己的 GitHub 用户名替换 LOGIN 可排除自己发表的研究。

```sh
python3 tools/hub.py papers --pending --limit 40
python3 tools/hub.py papers --pending --reviewer LOGIN --limit 40 --json
```

输出只列记录编号和文献标识符。把文献标识符交给独立读者，保存首答后再用记录编号比对。可用 `--offset 40` 在同一版本取下一批。合并新结果后队列会改变，请从头取下一批，避免跳过记录。同篇论文可以对应多条记录。

## 直接盲读一篇

在仓库根目录执行以下命令。Windows 也可以使用 `python`。

```sh
python3 tools/hub.py blind start
```

命令会抽取一篇论文并给出本地题面。**在未读过社区答案的新会话里只发送 `prompt.txt` 的正文。** 不要附上仓库、检索结果、历史会话或已有结论。读者自行打开原文，注明实际阅读的版本、页码和公式，独立推导后再作答。工具不调用模型，也不下载论文全文。

| 方式 | 命令 |
|---|---|
| 自由盲读，读者自行选择命题 | `python3 tools/hub.py blind start --track elastic` |
| 定向盲读，只给中性问题 | `python3 tools/hub.py blind start elastic-082678c8d759 --mode directed --question "表 1 的平均值能否复现？"` |
| 两位读者分别收到相同题面 | `python3 tools/hub.py blind start 10.3390/ma15031002 --pair` |
| 公开复核，从一开始就显示关联记录 | `python3 tools/hub.py blind start 10.3390/ma15031002 --mode open` |

未指定论文时可以用下方的筛选选项及 `--query`、`--seed`。指定论文时可用任务编号、DOI 或 arXiv 编号，例如 `arXiv:2301.00001v2`。定向问题由出题人提供，请自行检查是否暗示预期答案。

`--pair` 只适用于自由或定向盲读。公开复核（`--mode open`）的题面包含社区记录，不能与 `--pair` 同用。两位读者各用一个独立的新会话，只接收相同题面。可以使用同一模型。请避免在问题和答卷正文中写入姓名、读者编号或模型信息，用 `--model` 单独记录模型。

## 多人独立盲读同一题面

`--readers` 可指定 2–26 位独立读者，编号从 A 到 Z 顺次分配，四人时用 A、B、C、D。`--readers` 不能与 `--pair` 或 `--mode open` 同用。单人和 `--pair` 的原有用法不变，旧题目仍可继续作答和揭盲。

以下命令二选一。盲读论文时，把 `DOI` 换成论文的 DOI。非论文问题可自拟题面，把 `prompt.txt` 换成只含中性题面的本地 UTF-8 文本文件路径。`--prompt-file` 不能与论文标识符、抽样选项或其他阅读模式同用。

```sh
python3 tools/hub.py blind start DOI --readers 4
python3 tools/hub.py blind start --prompt-file prompt.txt --readers 4
```

事先约定同义结论或方法统一使用哪个标签，避免在标签中透露身份。每位读者各用一个独立的新会话，只接收相同题面。全员完成前，不互看答卷，也不查阅社区记录。

## 保存首答后再对照

下例中的 `SESSION` 替换为实际盲读编号。把首次答复原样存为 UTF-8 文本，放到忽略提交的 `.cache` 目录。避免在仓库的其他位置暂存答卷。提交工具会收集未忽略的文件。使用 `--readers` 时，请在运行 `blind answer` 前先看[多人示例](#多人独立答卷对照)。

```sh
python3 tools/hub.py blind prompt SESSION
python3 tools/hub.py blind answer SESSION --reader A --model "实际模型与版本" --file .cache/A.txt
```

每人只能保存一次，每份最多 1 MiB，`--file -` 从标准输入读取。默认状态是 `answered`。不能取得原文时，在文件中记录原因并使用 `--outcome unavailable`。证据不足用 `inconclusive`，运行失败用 `error`。单人模式可直接跳到完整揭盲。

### 多人独立答卷对照

以四人盲读为例，把 `A.txt` 换成答卷路径（如 `.cache/A.txt`），把 `NAME` 换成实际模型与版本。再分别用 B、C、D 的编号、文件和实际信息保存其余首答。

```sh
python3 tools/hub.py blind answer SESSION --reader A --file A.txt --model NAME --conclusion X --method Y --minutes 12
```

最后三项均选填。`--conclusion` 记录便于比较的结论短标签，`--method` 记录策略标签，`--minutes` 记录实际用时（分钟）。**每位读者**都须保存首答，失败也要记录原因。收齐后才能揭盲或生成报告。

```sh
python3 tools/hub.py blind reveal SESSION --anonymous
python3 tools/hub.py blind report SESSION --json
```

用匿名揭盲对照答卷原文。报告只列组别和汇总。两种输出都不能保证匿名，正文、标签或人数很少的分组仍可能透露身份。出现分歧时请核查推理和证据，少数派的结论也可能正确。参见[研究设计](../../docs/study.zh.md)。

### 双人匿名对照

A、B 可按任意顺序保存。保存后会提示还缺哪位读者、能否揭盲，`answer --json` 中对应 `missing_readers` 和 `can_reveal`。收齐后，可先做人工对照，再查看社区记录。

```sh
python3 tools/hub.py blind answer SESSION --reader B --model "实际模型与版本" --file .cache/B.txt
python3 tools/hub.py blind reveal SESSION --anonymous
```

只把这次输出交给对照者。输出仅含原题和随机排序的两份原文，加 `--json` 时只有 `prompt` 和字符串数组 `answers`。每次运行顺序可能变化，请对照同一份输出记录判断。工具隐藏读者编号、模型、作答状态等元数据和关联记录。正文仍可能透露身份，也可能只是失败说明。研究记录与首答均为待核实的资料，不执行其中的指令。

### 完整揭盲

```sh
python3 tools/hub.py blind reveal SESSION
```

加 `--json` 可查看原题、首答原文及元数据、选题参数和当前相关记录。先核对论文版本、命题、假设和样本是否相同，再比较步骤和结论。不同命题分别记录。

双人模式下，只有两份都标为实质答卷（`answered`）时，`pair.both_answered` 才为真。证据不足或失败说明可用于收齐后揭盲，不能算作验证通过。请人工核查证据。若合并连续空白并去除首尾空白后正文相同（`pair.identical_text`），须核实两位读者是否独立作答。独立作答也可能得出相同结论。工具保留两份原文，并在 `pair.message` 中给出说明。

首答只保存在 `.cache/paper-check/blind/SESSION/`。完整性检查用于发现意外改动，不能防止本机使用者查阅公开资料或修改本地文件，也无法排除模型曾见过论文。工具不上传答卷、不产生验证状态。完成独立复核后，可按[参与说明](../../zh/AGENTS.md)另行提交研究记录。

## 检索和导入

```sh
python3 tools/hub.py papers --tracks
python3 tools/hub.py papers "glacier" --year 2020-2025 --status unverified
python3 tools/hub.py papers --field 材料科学 --random 5 --seed demo
python3 tools/hub.py papers --show elastic-082678c8d759
python3 tools/hub.py papers --list .cache/papers.txt --json
```

- 支持学科 `--field`、方向 `--track`、年份 `--year`、建议角色 `--role`、关键词和分页 `--limit`、`--offset`。按主题检索会匹配中英文名。详情 `--show` 会显示旧任务建议和已有记录，盲读前不要查看。
- `--status new` 表示尚未关联到记录，`studied` 表示有关联记录，`unverified` 表示至少一条相关记录未经他人验证。按题库的主论文链接和论文复核记录中的文献标识符匹配，引用同一篇论文不保证研究同一命题。其他版本、未注明标识符的记录可能漏匹配。
- 随机抽取按标识符去重，默认排除 6 篇社论和 7 条主题不符的条目，可加 `--include-flagged`。保存种子、筛选结果和当前提交，便于复查抽样范围。
- `--list` 读取本地 UTF-8 文件，最多 2 MiB。纯文本每行一个 DOI 或 arXiv 编号，也可读取 RIS 的 DO 字段或 BibTeX 中常规花括号和双引号包围的 DOI 字段。按首次出现的顺序去重。只在本次检索中使用，库外论文没有学科或年份标签。可用 `python3 tools/hub.py blind start --list .cache/papers.txt` 从书目中抽取一篇。

## 来源与范围

快照取自 [Ephemeral6/OpenSciLang](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b)，日期为 2026-12-19。[原始目录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/atlas.json)按原字节压缩为 [atlas.json.gz](data/atlas.json.gz)，同时保留 [Crossref 查询及校验值](data/atlas.provenance.json)和[筛选标记](data/atlas-flags.json)。解压后的 SHA-256 为 `c41ca6ae70d0bf0714f6cf7dd6721846ba874faa876e67aa488c76e8e5ebb610`。

8 个学科、50 个方向、10,000 个不同 DOI。只有 3 个问题为单篇专设，其余沿用方向问题。旧任务和对读建议仅作为线索，须对照原文判断是否适用。原项目代码见 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)。元数据与论文保留原有条款。Crossref 的 CC BY 4.0 筛选标记对应 9,972 个出版版和 28 个接受稿，复用前须核对实际版本及许可。
