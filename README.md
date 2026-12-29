# Research Plot Toolkit

[![Tests](https://github.com/jocheng99/research-plot-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/jocheng99/research-plot-toolkit/actions/workflows/tests.yml)

A small set of Python/Matplotlib helpers for clear, reproducible research figures:
scoped styling, physical panel sizing, sequential labels, and multi-format export.
All example values are synthetic. There are no private datasets, model services or
API credentials.

![Three synthetic examples: mean and standard deviation, matched scatter, and an evolving heatmap](examples/synthetic_panels.png)

## Quick start

Python 3.10+ is required. Clone the repository (or download its source ZIP),
then install from its root. A virtual environment is recommended:

```bash
git clone https://github.com/jocheng99/research-plot-toolkit.git
cd research-plot-toolkit
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS/Linux,
or `.venv\Scripts\Activate.ps1` in Windows PowerShell. If activation is
restricted, use the environment's Python directly (`.venv/bin/python` or
`.venv\Scripts\python.exe`).

```bash
python -m pip install .
research-plot-demo --out outputs
```

The project is installed from source; no public package-index release is
assumed.

The command generates PNG (300 dpi by default), PDF, and SVG in the chosen
directory, creating it if necessary. Use `research-plot-demo --help` to
list options, or generate only the formats you want:

```bash
research-plot-demo --out outputs --formats png svg --dpi 300 --seed 42
```

Alternatively:

```bash
python -m research_plot_toolkit.demo --out outputs --seed 42 --dpi 600
python examples/custom_line.py
```

### Reuse the helpers

```python
import matplotlib.pyplot as plt
import numpy as np
from research_plot_toolkit import publication_style, figure_size, panel_labels, save_figure

x = np.linspace(0, 5, 100)
with publication_style(font_size=9):
    fig, axes = plt.subplots(1, 2, figsize=figure_size(180, 70),
                             layout="constrained")
    axes[0].plot(x, np.exp(-x), marker="o", markevery=15)
    axes[1].plot(x, x**2, linestyle="--")
    axes[0].set(xlabel="x", ylabel="exp(-x)")
    axes[1].set(xlabel="x", ylabel="x²")
    panel_labels(axes.flat)
    save_figure(fig, "outputs/example")
    plt.close(fig)
```

- `publication_style()` is temporary; it restores your settings, including when exceptions occur.
- `figure_size(180, 70)` gives exact dimensions in millimeters, converted to inches.
- `panel_labels()` labels panels in the provided reading order.
- `save_figure()` exports all requested formats without cropping by default. Use
  an extension-free stem. Existing files at the same paths are overwritten.

### API reference

| Function | Important parameters | Return value |
| --- | --- | --- |
| `publication_style()` | `font_size=9`, `font_family="DejaVu Sans"` | Scoped context manager |
| `figure_size()` | Positive width and height in mm | `(width, height)` in inches |
| `panel_labels()` | Axes in reading order, `start=0`, `x=.02`, `y=.98` | Matplotlib Text objects |
| `save_figure()` | Figure, extension-free stem, `formats=("png","pdf","svg")`, `dpi=300`, `tight=False` | Output paths in requested order |

Pass only the intended data axes to `panel_labels()`; do not include a colorbar
axis. Use `matplotlib.pyplot.close(fig)` when finished with a figure.
`tight=True` crops the figure and may change exported dimensions. A raster
export has integer pixel dimensions; PDF/SVG can retain vector artists, but
rasterized artists remain rasterized. Fonts must be installed locally; the
default font is not guaranteed to cover all scripts.

### v0.2: repeatable layouts and safe export

```python
from research_plot_toolkit import (
    column_size, select_font_families, font_report, publication_style,
    share_color_scale, align_axis_limits, shared_legend, save_batch,
)
import matplotlib.pyplot as plt
import numpy as np

families = select_font_families(["DejaVu Sans"], cjk=True)
print(font_report(families, "Time 时间"))
with publication_style(font_family=families):
    fig, axes = plt.subplots(1, 2, figsize=column_size("double", 70),
                             layout="constrained")
    first = axes[0].imshow(np.arange(9).reshape(3, 3))
    second = axes[1].imshow(np.arange(1, 10).reshape(3, 3))
    share_color_scale([first, second], vmin=0, vmax=10, cmap="viridis")
    fig.colorbar(first, ax=list(axes), label="Response (a.u.)")
    align_axis_limits(axes, x=True, y=True)
    save_batch([(fig, "outputs/comparison")], formats=("png", "pdf", "svg"))
    plt.close(fig)
```

| Helper | Important behavior |
| --- | --- |
| `column_size("single", 70)` | 89 mm wide, height specified in mm; `"double"` = 180 mm, or `"custom"` with `width_mm`. These are generic starting points, not journal specifications. |
| `select_font_families(..., cjk=True)` | Detects installed family names; tries common Chinese fonts after preferred fonts. Does not install fonts. |
| `font_report(families, text)` | Reports installed/missing families and approximate glyph coverage (one regular face per family, no mathtext/layout guarantee). |
| `pdf_font_report(path)` | Optional local Poppler `pdffonts` check of actual PDF font embedding; explicit unknown status if unavailable. |
| `share_color_scale(images, vmin=..., vmax=...)` | Common linear normalization and colormap; omitted limits use finite unmasked data. |
| `align_axis_limits(axes, x=True, y=True)` | Unifies existing limits on matching scales and directions. |
| `shared_legend(fig, axes)` | One figure legend, deduplicated labels in first-seen order; does not remove old legends. |
| `save_figure(..., overwrite=False, metadata=True)` | Refuses existing targets; writes optional JSON export record while returning figure paths. |
| `save_batch([(fig, stem), ...])` | Validates filenames and collisions for all figures first; by default refuses overwrite and writes JSON records. |

Save with `svg_text="path"` if SVG must not rely on viewer-installed fonts.
This outlines glyphs, sacrificing editable text; default SVG behavior still
follows Matplotlib settings. Under `publication_style`, PDF uses Type 42 font
policy. If Poppler's `pdffonts` executable is available locally, metadata also checks
actual PDF embedding; if not available, the embedding status remains unknown.
Neither policy nor glyph coverage advice proves final appearance: inspect
vector output in your target viewer. JSON records store requested and observed sizes (best-effort MediaBox
inspection for toolkit-generated PDF), DPI, version, font policy and output
basenames/sizes; they do not store the plot text or raw data. A tight crop may
change dimensions. The outputs are staged before each figure is published;
an I/O error or concurrent writer can leave a subset of files. A batch does
not undo completed figures if a later figure fails.

Render three standalone synthetic time-height, scatter and common-scale
heatmap examples:

```bash
research-plot-demo --gallery --out outputs/gallery --metadata --no-overwrite --svg-text path
```

### Figure design guidelines

- Pair color with marker shape or line style for categorical traces.
- Use perceptually ordered colormaps (e.g. viridis) for continuous quantities;
  label the colorbar and disclose fixed limits when comparing panels.
- Define error bars honestly (SD, SE, or confidence interval) and sample size.
  The demo reports sample SD, not uncertainty of the mean.
- Prefer vector PDF/SVG for line work and check font embedding, physical size,
  and resolution against the intended venue's submission requirements.
- No hidden smoothing, normalization, or statistical transformations are
  included in the plotting helpers; do those explicitly in analysis code.
- The style is a starting point, not a guarantee of compliance with any journal.

### Tests

```bash
python -m unittest discover -s tests -v
```

For headless systems, set the environment variable `MPLBACKEND=Agg` before
running the demo or tests (`export MPLBACKEND=Agg` in Bash or
`$env:MPLBACKEND = "Agg"` in PowerShell). The test suite uses the Pillow image
library to verify raster dimensions; it is installed automatically with
Matplotlib and can also be installed explicitly with `python -m pip install ".[test]"`.
CI checks Ubuntu and Windows on Python 3.10 and 3.12.

See [CONTRIBUTING.md](CONTRIBUTING.md) for reproducible bug reports and tests,
and [CHANGELOG.md](CHANGELOG.md) for changes.

## 中文说明

本项目适用于通用科研绘图，重点不是封装复杂分析，而是统一图表风格、物理尺寸、
分图标签和输出格式。示例只有随机种子固定的合成数据，不需要外部数据或网络服务。

- 安装：先克隆仓库或下载源码 ZIP；进入源码根目录后运行 `python -m pip install .`。
- 运行：`research-plot-demo --out outputs`
- 并排展示均值与标准差、散点与 1:1 参考线、时序热图；默认同时输出 PNG/PDF/SVG。
- 自定义字体、字号、尺寸，使用标记与线型辅助辨色，统一子图标签。
- 若需要更改输出路径、DPI 或随机种子，使用命令行参数；不要无声明改变真实测量数据。
- 复用时参照 `examples/custom_line.py`；所有坐标轴均应注明真实物理单位。
- 默认保留毫米尺寸，适合先确定论文版面后出图；具体期刊的最新尺寸和字体要求仍需核实。
- v0.2 新增通用单栏/双栏/自定义毫米尺寸、已安装字体检测、共享线性色标/坐标轴/图例、批量导出和 JSON 尺寸/输出配置记录。字体报告只是提示，不保证最终排版或嵌入。
- 原 `save_figure` 的默认覆盖行为保留；使用 `overwrite=False` 或 `save_batch` 默认保护原文件。命令行可加 `--no-overwrite --metadata`。
- 三张独立示例：`research-plot-demo --gallery --out outputs/gallery --metadata --no-overwrite`；仅使用合成数据。
- 测试：`python -m unittest discover -s tests -v`。详见上文 API 表及 [贡献说明](CONTRIBUTING.md)。

## License

MIT.
