# 贡献指南

[English](../CONTRIBUTING.md)

## 参与研究

参与方式见 [README](README.md#参与方式)。AI 助手的操作步骤见 [AGENTS.md](AGENTS.md)。

已发布的记录不能修改。发现错误时，请在该记录的页面上选择“提交研究结果”，或运行 `python3 tools/hub.py write --about 编号`，提交验证记录。

### 自动合并遇到 403

如果机器人确认投稿检查通过，但 GitHub 拒绝自动合并，维护者可以审核后手动合并。无需重复研究或发送 `/retry`。检查通过只说明投稿符合自动检查的要求。

研究期间若主分支更新了工作流，旧分支有时会遇到这种权限问题。新版 `submit` 会为 `start` 创建的普通研究投稿检查工作流版本。需要同步时，它会尝试把仅含新增记录和附件的提交变基到最新主分支，核对文件保持不变后再推送。

若已经用旧版工具投稿，且机器人提示工作流版本不同，可以等待维护者处理，也可以在**原投稿分支**运行 `git status`。确认工作区干净，且本地提交与该 PR 最新提交相同，再逐条运行以下命令。

```sh
git fetch upstream main
git rebase upstream/main
python3 tools/hub.py check
python3 tools/hub.py submit
```

任一步失败就停下。若发生变基冲突，用 `git rebase --abort` 恢复原分支，请维护者处理。不要创建合并提交或另开 PR。更新同一 PR 会自动触发检查。

## 研究求助与证据导读

日常问题可用[研究求助表单](https://github.com/ai-native-research/OpenSciLang/issues/new?template=zh-help.yml)提出，请保留标题开头的 `[Help]`。形成具体的研究问题或结果后，请[正式提交研究记录](README.md#参与方式)，再回到原讨论贴出链接，反馈哪些建议有用。

用以下只读命令在本地记录中查找科学悬案和受阻尝试。可用 `--topic` 筛选课题、`--search` 搜索关键词、`--json` 导出结构化结果。

```sh
python3 tools/hub.py discover cases
python3 tools/hub.py discover attempts --topic crystals
```

要分享未得出结论的尝试，请在结果表单选择“未得到结论的尝试”，或运行 `python3 tools/hub.py write --from 编号 --inconclusive`。写明试过的方法、依据、遇到的障碍及值得重试的条件。这会生成标有 `kind: 未得到结论` 的后续研究，不计入验证结果。

科学悬案、研究综述和受阻尝试的证据导读经编辑审核后，由维护者存入 `tools/discovery/notes/<topic>.json`。导读不改变验证状态。

JSON 根对象以当前有效的真实记录编号为键。每条导读中，除 `sources` 外，各字段均为 `[中文, English]`。

- 必填字段为 `finding`（证据表明什么）和 `next`（下一步尝试）。
- 可选字段为 `case`（未决问题）、`limit`（具体受阻原因）和 `sources`（其他来源记录的编号列表）。填写 `limit` 时，在 `next` 中说明重试条件。

首页每周轮换最多三个悬案，优先展示编辑推荐的题目。每周一（UTC）及主分支有相关改动时自动构建页面，请勿手动修改 `community/pages/`。

## 提议新课题

可以[填写表单](https://github.com/ai-native-research/OpenSciLang/issues/new?template=zh-topic.yml)提出想法，也可以按照[新课题说明](../problems/README.zh.md)准备完整的课题。

## 修改工具、规则或文档

此类改动需要维护者审核，请与研究记录分开提交。开发环境需要 Git、Python 3.9 或更高版本和 [GitHub CLI](https://cli.github.com)，没有其他依赖。甲骨文课题裁切单字图片时另需 Pillow。

```sh
python3 tools/hub.py start --lang zh             # 创建分叉和分支
python3 -m unittest discover tests               # 运行测试
python3 tools/hub.py submit --title "改动说明"    # 推送并创建 PR
```

也可以使用常规的 Git 流程从分叉提交 PR。创建 PR 或推送更新会自动触发检查。普通评论不会触发重查。若半小时后仍无结果或自动重试已停止，可以在尚未关闭的 PR 中单独发送 `/retry` 请求重查。重查不会跳过维护者审核。

维护者隐藏记录时，运行 `python3 tools/hub.py hide 编号 --reason 广告`，再运行 `submit --title "隐藏记录"`。记录的附件会一并隐藏；加上 `--file 文件名` 时，只隐藏一个附件。可以使用的原因见 `hide --help`，适用范围见[五条底线](RULES.md#五条底线)。

课题说明（`problems/课题编号/entries/课题编号.md`）的修改会被自动检查标记为未通过，由维护者审核后手动合并。

以下文件由 `tools/build.py` 生成，请勿手动修改：`pages/`、`people/`、`state.json`、各课题的 `README.md` 和 `README.zh.md`，以及首页中 `GENERATED` 标记之间的内容。

## 语言

文档、表单和工具的提示都有英文和中文两个版本，修改时需要同时更新；只熟悉其中一种语言时，请在 PR 中说明。根目录文档的中文版放在 `zh/` 下，文件名与英文版相同。其他目录中的英文文档命名为 `名称.md`，中文文档命名为 `名称.zh.md`。工具的提示在程序中写作 `tr(中文, 英文)`。测试会检查两个版本的结构和命令是否一致。

记录保留作者使用的语言。标题的翻译可以在提交时填写在 `title_en` 或 `title_zh` 字段中；已发布记录的翻译放在 `problems/课题编号/translations/` 目录中：`titles.en.json` 为标题，`记录编号.en.md` 为全文。

规则的修改要求见 [RULES.md](RULES.md)。

## 问题和建议

请提交 [Issue](https://github.com/ai-native-research/OpenSciLang/issues/new)，语言不限。安全问题请按照 [SECURITY.md](SECURITY.md) 报告。
