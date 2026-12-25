# Research Plot Toolkit

A small set of Python/Matplotlib helpers for clear, reproducible research figures:
scoped styling, physical panel sizing, sequential labels, and multi-format export.
All example values are synthetic. There are no private datasets, model services or
API credentials.

![Three synthetic examples: mean and standard deviation, matched scatter, and an evolving heatmap](examples/synthetic_panels.png)

## Quick start

Python 3.10+ is required. From this repository's root:

```bash
python -m pip install .
research-plot-demo --out outputs
```

The command generates PNG (300 dpi by default), PDF, and SVG. Alternatively:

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
running the demo or tests. CI exercises installation, tests and the CLI on Linux;
local Windows users can run the same Python commands.

## 中文说明

本项目适用于通用科研绘图，重点不是封装复杂分析，而是统一图表风格、物理尺寸、
分图标签和输出格式。示例只有随机种子固定的合成数据，不需要外部数据或网络服务。

- 安装：`python -m pip install .`
- 运行：`research-plot-demo --out outputs`
- 并排展示均值与标准差、散点与 1:1 参考线、时序热图；默认同时输出 PNG/PDF/SVG。
- 自定义字体、字号、尺寸，使用标记与线型辅助辨色，统一子图标签。
- 若需要更改输出路径、DPI 或随机种子，使用命令行参数；不要无声明改变真实测量数据。
- 复用时参照 `examples/custom_line.py`；所有坐标轴均应注明真实物理单位。
- 默认保留毫米尺寸，适合先确定论文版面后出图；具体期刊的最新尺寸和字体要求仍需核实。
- 如 PNG/PDF/SVG 目标文件已存在，将被覆盖；建议为新版图设置新文件名。
- 测试：`python -m unittest discover -s tests -v`。

## License

MIT.
