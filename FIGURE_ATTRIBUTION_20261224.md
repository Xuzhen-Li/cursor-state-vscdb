# Figure attribution (2026-12-24)

New teaching figures for this repository. All five are **schematics / teaching diagrams** drawn by the Python scripts in `figures/verified_20261224/scripts/`. They are not experimental data and use no external images.

Guides: [English](figures/verified_20261224/README.md) | [中文](figures/verified_20261224/README.zh.md)

| Figure | Size (px) | Licence | Source / generating script | SHA-256 |
| --- | --- | --- | --- | --- |
| [fig01_storage_and_tables.png](figures/verified_20261224/fig01_storage_and_tables.png)<br>state.vscdb, its tables, WAL side files, and transcript files | 2000 x 1200, 300 DPI PNG | CC0 1.0 | [scripts/generate_figures.py](figures/verified_20261224/scripts/generate_figures.py) with [scripts/draw_helpers.py](figures/verified_20261224/scripts/draw_helpers.py) | `bd2109ad92796eb9ae33b57e33be02a56f4c79d5eb5a3e7356aeafe5ff5ef4ea` |
| [fig02_diagnose_open_modes.png](figures/verified_20261224/fig02_diagnose_open_modes.png)<br>How diagnose.sh opens the database in three situations | 2000 x 1180, 300 DPI PNG | CC0 1.0 | [scripts/generate_figures.py](figures/verified_20261224/scripts/generate_figures.py) with [scripts/draw_helpers.py](figures/verified_20261224/scripts/draw_helpers.py) | `9d95943ddc0407682cbc6cba9b5992cb521904787f0cbc36755d4019f221edc3` |
| [fig03_size_guide_and_symptoms.png](figures/verified_20261224/fig03_size_guide_and_symptoms.png)<br>Size rule of thumb and symptoms that look like a network fault | 2000 x 1120, 300 DPI PNG | CC0 1.0 | [scripts/generate_figures.py](figures/verified_20261224/scripts/generate_figures.py) with [scripts/draw_helpers.py](figures/verified_20261224/scripts/draw_helpers.py) | `0cd6f4bdc2afcab8a60c7772fe7ee724d557ef3b84728bb05934701d7dc2aad6` |
| [fig04_emergency_recovery.png](figures/verified_20261224/fig04_emergency_recovery.png)<br>Move the database aside (mv, never rm) and the A/B check | 2000 x 1200, 300 DPI PNG | CC0 1.0 | [scripts/generate_figures.py](figures/verified_20261224/scripts/generate_figures.py) with [scripts/draw_helpers.py](figures/verified_20261224/scripts/draw_helpers.py) | `150af0627631b219b27f64cc1bfdb10a28d170aa6f7ee13a8b4fb4f09e4dab2e` |
| [fig05_cleanup_order_and_gc.png](figures/verified_20261224/fig05_cleanup_order_and_gc.png)<br>Preferred cleanup order, GC measurements, what not to start with | 2000 x 1240, 300 DPI PNG | CC0 1.0 | [scripts/generate_figures.py](figures/verified_20261224/scripts/generate_figures.py) with [scripts/draw_helpers.py](figures/verified_20261224/scripts/draw_helpers.py) | `4505e8cc98f43787baf5b2901bd4a6e40da8a19d7c3f9589cc6056c1566d27cb` |

## Licence

The figures and the two drawing scripts in `figures/verified_20261224/` are released under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). Repository licence: MIT. No third-party images are included. Fonts used at render time (Noto Sans CJK, DejaVu Sans Mono) are not redistributed.

## Reproduce

```bash
cd figures/verified_20261224
python3 scripts/generate_figures.py
sha256sum *.png
```

Needs Python 3 and Pillow. The script refuses to overwrite existing files; pass another output folder as the first argument to render elsewhere, then compare checksums.

## 中文说明

本仓库新增的 5 张图都是教学示意图，由 `figures/verified_20261224/scripts/` 中的 Python 脚本绘制，不是实验数据，也没有使用外部图片。图和绘图脚本以 CC0 1.0 发布。上表列出每张图的尺寸、许可、生成脚本和 SHA-256。
