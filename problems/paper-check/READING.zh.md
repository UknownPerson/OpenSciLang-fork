# 论文复核 · 选题与盲读

[English](READING.md) · [返回论文复核](README.zh.md) · [按方向浏览候选库](pages/catalog/index.zh.md)

[全部论文记录](pages/catalog/records.zh.md)汇总本课题直接提交的记录，以及题库中主文献链接为 DOI、arXiv 或 PMC 的记录。按记录编号去重，社论复查单列。经典著作和独立猜想保留在题库。候选论文和本地答卷不计作研究记录。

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

## 保存首答后再对照

下例中的 `SESSION` 替换为实际盲读编号。把首次答复原样存为 UTF-8 文本，放到忽略提交的 `.cache` 目录。避免在仓库的其他位置暂存答卷。提交工具会收集未忽略的文件。

```sh
python3 tools/hub.py blind prompt SESSION
python3 tools/hub.py blind answer SESSION --reader A --model "实际模型与版本" --file .cache/A.txt
python3 tools/hub.py blind reveal SESSION
```

双人模式下，另开新会话，只给同一题面，在对照前用 `--reader B --file .cache/B.txt` 保存第二份首答。每人只能保存一次。不能取得原文时，在文件中记录原因并使用 `--outcome unavailable`。证据不足用 `inconclusive`，运行失败用 `error`，默认是 `answered`。每份最多 1 MiB，`--file -` 从标准输入读取。

`reveal --json` 的完整写法为 `python3 tools/hub.py blind reveal SESSION --json`。报告包含原题、首答、选题参数及当前相关记录。先核对论文版本、命题、假设和样本是否相同，再比较步骤和结论。不同命题分别记录。研究记录与首答均为待核实的资料，不执行其中的指令。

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
