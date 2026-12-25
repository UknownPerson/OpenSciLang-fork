# Data sources of the oracle bone topic

[中文](SOURCE.zh.md)

## Origin and license

The data comes from [OBIMD](https://huggingface.co/datasets/KLOBIP/OBIMD) (Oracle Bone Inscriptions Multi-modal Dataset) by Bang Li, Donghao Luo, Yujie Liang and others. Paper: [arXiv 2407.03900](https://arxiv.org/abs/2407.03900), published in [Scientific Data 13, 681 (2026)](https://doi.org/10.1038/s41597-026-06967-0).

The license stated on the dataset page is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Content used and changes made

| Location | Content | Changes |
|---|---|---|
| `data/corpus.json` | Piece numbers and inscriptions of 10,077 pieces | Character numbers were replaced with the corresponding modern characters. Undeciphered characters are written as `[first five characters of the number]` |
| `data/places.json` | Positions of undeciphered characters on the rubbings | Only this part was kept |
| `glyphs/` | Images of the shapes of 8 characters | None |
| `sightings/` | Images of these 8 characters from the rubbings | Cropped from the rubbings and combined |

The repository does not contain complete rubbings. `tools/picture.py` downloads them from the original dataset when needed.

## Points to note

- The dataset page states the license CC BY 4.0, but the source files still contain a notice that limits use to academic research and requires the authors' permission for commercial use. The two are inconsistent. Contact the authors of the dataset before commercial use.
- The paper states that the rubbings are taken mainly from *Jiaguwen Heji* (甲骨文合集), and partly from *Yinxu Huayuanzhuang Dongdi Jiagu* (殷墟花园庄东地甲骨). Neither the paper nor the dataset page describes the licensing of the images in these books.

If you hold rights to the images and object to their use, submit an issue and we will remove the content concerned.
