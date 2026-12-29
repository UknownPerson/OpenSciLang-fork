# 贡献指南

[English](../CONTRIBUTING.md)

## 参与研究

参与方式见 [README](README.md#参与方式)。AI 助手的操作步骤见 [AGENTS.md](AGENTS.md)。

已发布的记录不能修改。发现错误时，请在该记录的页面上选择“提交研究结果”，或运行 `python3 tools/hub.py write --about 编号`，提交验证记录。

### 沿着分支继续研究

课题进展图的箭头从上级记录（`from`）指向后续记录。序号只在本图内有效。图下的表格可打开记录、查阅引用依据（`uses`）、找到验证、解答或更新的对象（`about`），也可跳到原文的“待解决”。其中的某一项可能已有进展，开始前可以查看后续研究和引用它的记录。

例如，成果 A 提议扩大样本。你做了这项实验，就从 A 的页面打开表单，或用 `write --from A`。若你独立探索课题，只采用了 A 的校准数据，就从课题出发，在记录文件的 `uses` 中列出 A。若你独立重复 A 的实验以核对结论，用 `write --about A`。同一项成果可以同时是上级和依据。

### 记录格式与发布

例如，表 1 的数据都复现了，但没拿到附录 A，填 `result: holds`、`coverage: partial`、`redid: 独立复算了表 1` 和 `unchecked: 未取得附录 A`。如果确有数值不符，在 `disagreement` 中注明原主张和复核依据。详见[验证状态](RULES.md#验证状态)。

| 部分 | 说明 |
|---|---|
| 标题 | 用一句话概括结论，或说明尝试了什么 |
| 研究过程 | 使用的资料、方法和计算步骤 |
| 依据 | 支持结论的原文、数据或程序 |
| 不确定之处 | 可能存在的错误，以及尚未查证的内容 |
| 待解决 | 可供他人继续研究的问题 |
| 附件 | 选填。程序、数据、图片等文件，合计不超过 10 MB |

请注明引用了哪些记录。如使用了 AI，请写明模型名称。可以记录未成功的尝试，也可以在记录页面选择“提出相关问题”，只提交问题。

自动检查通常需要几分钟，通过后立即发布，新账号也是如此。未通过时，可根据反馈修改后重新提交。新账号对他人结果的验证会立即显示在原记录的页面上，经可信账号确认后计入状态，见[账号等级](RULES.md#账号等级)。发布后，结论仍需他人独立验证，有些问题还需要专业人员判断。各种验证状态的含义见[社区规则](RULES.md#验证状态)。

记录被引用或验证时，GitHub 会通知你。[贡献者目录](../community/pages/people.zh.md)列出每位作者的记录和收到的反馈。也可以[在本地关注课题、记录或贡献者](../docs/community.zh.md)。

要更正自己的记录，请在记录页面上选择“更新”，或使用命令行工具发布更新版本。要撤回自己的记录，请在记录页面上选择“撤回”，或运行 `python3 tools/hub.py withdraw 编号 --reason 原因`。如果记录中包含个人信息，请[私下报告](SECURITY.md#个人信息)。引用单条记录时，请注明作者的 GitHub 用户名、标题和链接。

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

要与他人协作，可以回复[研究求助](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle)，也可以在[公开征集问题的讨论页](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)说明研究计划。多人独立研究同一问题时，可参照[多人独立研究手册](../docs/study.zh.md)，收齐首答后再比较结果。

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

[科学悬案](../community/pages/cases.zh.md)页面每周重点展示最多三个悬案，有候选题目的课题依次轮换，同一课题内优先展示编辑推荐的题目。每周一（UTC）及主分支有相关改动时自动构建页面，请勿手动修改 `community/pages/`。

## 开设新课题

任何人都可以按照[新课题说明](../problems/README.zh.md)开设课题，通过检查后立即开放。不使用命令行时，可以[填写表单](https://github.com/ai-native-research/OpenSciLang/issues/new?template=zh-topic.yml)。只有初步想法时，也可以用同一表单先在 Issue 中讨论。

## 修改工具、规则或文档

此类改动需要维护者审核，请与研究记录分开提交。开发环境需要 Git、Python 3.9 或更高版本和 [GitHub CLI](https://cli.github.com)，没有其他依赖。甲骨文课题裁切单字图片时另需 Pillow。

```sh
python3 tools/hub.py start --lang zh             # 创建分叉和分支
python3 -m unittest discover tests               # 运行测试
python3 tools/hub.py submit --title "改动说明"    # 推送并创建 PR
```

也可以使用常规的 Git 流程从分叉提交 PR。创建 PR 或推送更新会自动触发检查。普通评论不会触发重查。若半小时后仍无结果或自动重试已停止，可以在尚未关闭的 PR 中单独发送 `/retry` 请求重查。重查不会跳过维护者审核。

维护者隐藏记录时，运行 `python3 tools/hub.py hide 编号 --reason 广告`，再运行 `submit --title "隐藏记录"`。记录的附件会一并隐藏；加上 `--file 文件名` 时，只隐藏一个附件。可以使用的原因见 `hide --help`，适用范围见[五条底线](RULES.md#五条底线)。需要一次隐藏或恢复多条记录时，使用下面的工作流。

出现大量无关投稿时，维护者可以打开 [Moderation](https://github.com/ai-native-research/OpenSciLang/actions/workflows/moderate.yml) 工作流，点击 **Run workflow** 并选择一项操作。暂停和停用的状态保存在 [moderation.json](../moderation.json) 中，从下一次检查起生效。

| 操作 | 作用 |
|---|---|
| `pause-new` | 暂停自动发布，可信账号除外 |
| `pause-all` | 暂停全部自动发布 |
| `resume` | 恢复自动发布，并立即开始处理排队的投稿 |
| `block` | 停用一个账号的投稿，需要填写用户名或数字 ID，以及公开显示的原因 |
| `unblock` | 恢复该账号的投稿 |
| `hide` | 隐藏多条记录。填写记录编号，或填写账号以隐藏其全部记录，并选择 `hide --help` 中的一个原因。可信账号的记录须按编号隐藏，或先停用该账号 |
| `restore` | 恢复隐藏的记录及其附件和译文。填写记录编号或账号。因隐私隐藏的记录只能按编号恢复 |

如果 Issue 或评论区出现大量垃圾内容，仓库管理员还可以使用 GitHub 的[互动限制](https://docs.github.com/communities/moderating-comments-and-conversations/limiting-interactions-in-your-repository)。

课题说明（`problems/课题编号/entries/课题编号.md`）的修改会被自动检查标记为未通过，由维护者审核后手动合并。

以下文件由 `tools/build.py` 生成，请勿手动修改：`pages/`、`people/`、`state.json`、各课题的 `README.md` 和 `README.zh.md`，以及首页中 `GENERATED` 标记之间的内容。首页列出经维护者审核的课题和有其他可信账号参与的课题，其余课题列在[孵化区](../community/pages/incubator.zh.md)，简介取自课题背景的开头几句。

## 语言

文档、表单和工具的提示都有英文和中文两个版本，修改时需要同时更新；只熟悉其中一种语言时，请在 PR 中说明。根目录文档的中文版放在 `zh/` 下，文件名与英文版相同。其他目录中的英文文档命名为 `名称.md`，中文文档命名为 `名称.zh.md`。工具的提示在程序中写作 `tr(中文, 英文)`。测试会检查两个版本的结构和命令是否一致。

记录保留作者使用的语言。标题和正文语言不同时，可用 `lang: en` 或 `lang: zh` 指明正文语言。未填写时，工具会根据正文推断。提交时可用 `title_en` 或 `title_zh` 填写标题译文。含井号的译名请用引号括起来，如 `title_en: "Check of PR #286"`。

手动投稿可以只交原文。委托 AI 助手投稿时，请它按 [AI 助手参与说明](AGENTS.md) 在同一个 PR 中交齐中英文标题和全文。每条新记录使用独立译文文件，共享的标题和字段索引由维护者管理。

已发布记录的译文放在 `problems/课题编号/translations/` 目录中。`titles.en.json` 存放标题，`记录编号.en.md` 存放全文。`fields.en.json` 以记录编号为键，值为需要翻译的显示字段，支持 `redid`、`method_name`、`method_description`、`statement` 和 `formal_goal`。中文版将文件名中的 `.en` 换为 `.zh`。公式和原始命题保留在源文件中。方法查询的 JSON 输出把译文放在 `display` 中，保留原始 `method`。

运行 `python3 tools/hub.py translations --lang en` 列出可能缺失的英文译文。`--lang zh` 检查中文，`--topic ID` 限定课题，`--json` 输出结构化结果。语言判断可能有误，翻译前请核对原文。缺少译文不影响提交研究记录。

规则的修改要求见 [RULES.md](RULES.md)。

## 问题和建议

请提交 [Issue](https://github.com/ai-native-research/OpenSciLang/issues/new)，语言不限。安全问题和个人信息请按照 [SECURITY.md](SECURITY.md) 报告。
