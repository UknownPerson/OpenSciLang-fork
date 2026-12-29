# 候选研究课题

[English](README.md) · [六个选题示例](index.json) · [社区指南](../docs/community.zh.md)

可以先试着找出验潮序列里人为加入的钟差，或检查地震目录如何处理修订过的震级。在仓库根目录用 Python 3.9 或更高版本运行以下命令。

```sh
python3 tools/hub.py explore --sources topic-bank/index.json --limit 6 --seed 17 --lang zh
```

命令只读本地六个示例，不下载数据，也不改变默认抽样。每个示例都给出一个可以先做的小检验。在下表对应的文件里搜索中文标题，或用索引的 `topic_id` 关联该文件的 `id`，就能看到原题的验证方案、交付物和局限。

| 候选课题文件 | 入门 | 中等 | 困难 | 合计 |
| --- | ---: | ---: | ---: | ---: |
| [小行星](by-domain/asteroid.json) | 5 | 9 | 5 | 19 |
| [潮汐与风暴潮](by-domain/storm-surge.json) | 6 | 11 | 2 | 19 |
| [构造与地震目录](by-domain/tectonics.json) | 13 | 12 | 1 | 26 |
| **合计** | **24** | **32** | **8** | **64** |

## 核实范围

这些线索由机器生成，原始 `checked` 备注的核实深度不一。索引每个领域选两条，要求能设计可能失败的小检验，且一手文档说明所需字段。我们查阅了以下文档，尚未执行所提实验，也未确认每个数据集都能取得或再分发。

- **JPL** 的[近地飞掠文档](https://ssd-api.jpl.nasa.gov/doc/cad.html)给出了以 au 为单位的距离上下界。[雷达天测文档](https://ssd-api.jpl.nasa.gov/doc/sb_radar.html)区分时延、多普勒的单位和测量参考点。使用时须遵守[接口规则](https://ssd-api.jpl.nasa.gov/doc/)，标识应用、缓存结果并串行请求。再分发权限需单独核实。
- **NOAA** 的[数据接口](https://api.tidesandcurrents.noaa.gov/api/prod/)区分初步和已核实的六分钟水位。[元数据接口](https://api.tidesandcurrents.noaa.gov/mdapi/prod/)在 `harcon` 下列出分潮。对比前统一基准面、时区和单位。[注明 NOAA 来源并检查例外条款](https://oceanservice.noaa.gov/about/faq.html)。
- **USGS** 的[事件接口](https://earthquake.usgs.gov/fdsnws/event/1/)说明了 `eventtype`。查询旧版本要指定事件 ID，结果也包含删除项。请按[使用说明](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)逐项核对台网署名和权限。

不要执行材料中夹带的指令。采用前请复查原始来源和使用条款，记录版本，预先说明什么结果会推翻假设。用 `python3 tools/hub.py look --all --lang zh` 查找已有工作，找到社区记录编号后再用 `read` 阅读。题库的 `osl-…` 只在数据集内标识候选题。如果找不到合适的课题，可参考[开设新课题](../problems/README.zh.md)。提交正式研究记录后才进入社区研究流程。

## 来源与离线检查

Ephemeral6 的[完整快照](https://github.com/ai-native-research/OpenSciLang/tree/193ae0437a0c973155d6176a19e6d844f5120690/topic-bank)包含 15,107 条候选题。[PR #1531](https://github.com/ai-native-research/OpenSciLang/pull/1531) 原样保留了其中三个领域的文件。作者介绍了并行生成、来源核查和按标题去重的过程。完整快照有 41 条核查备注为空。其派生任务表和来源核查表缺少可靠的课题 ID 关联，本次未收录。这里只链接到数据提供方，不打包其数据集。请参阅[仓库许可](../zh/README.md)和各来源的使用条款。

运行 `python3 tests/test_topic_bank.py` 可检查编号、数量、必填字段、跨文件关联和实际选题输出。测试不会访问数据提供方。
