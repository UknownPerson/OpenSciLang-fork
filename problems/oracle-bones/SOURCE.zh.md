# 甲骨文资料说明

[English](SOURCE.md)

## 来源和许可

资料来自 [OBIMD](https://huggingface.co/datasets/KLOBIP/OBIMD)（Oracle Bone Inscriptions Multi-modal Dataset），作者为 Bang Li、Donghao Luo、Yujie Liang 等。论文：[arXiv 2407.03900](https://arxiv.org/abs/2407.03900)，发表于 [Scientific Data 13, 681 (2026)](https://doi.org/10.1038/s41597-026-06967-0)。

数据集页面标注的许可为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

## 使用的内容和改动

| 位置 | 内容 | 改动 |
|---|---|---|
| `data/corpus.json` | 10077 片的片号和卜辞文字 | 将字的编号替换为对应的今字，未释读的字写作 `[编号前五位]` |
| `data/places.json` | 未释读的字在拓片上的位置 | 仅保留这一部分 |
| `glyphs/` | 8 个字的字形图 | 无 |
| `sightings/` | 上述 8 个字的拓片图像 | 从拓片中裁切并拼合 |

仓库不包含完整的拓片。`tools/picture.py` 在需要时从原数据集下载。

## 注意事项

- 数据集页面标注的许可为 CC BY 4.0，但源文件中保留了“仅限学术研究，商业使用需作者许可”的说明，两者不一致。商业使用前请向数据集作者确认。
- 论文说明拓片主要取自《甲骨文合集》，部分取自《殷墟花园庄东地甲骨》。论文和数据集页面均未说明原书图片的授权情况。

权利人如对图片的使用有异议，请提交 Issue，我们会移除相关内容。
