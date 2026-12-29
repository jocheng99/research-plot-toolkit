"""Reproducible example figures based entirely on synthetic data."""

import argparse
from pathlib import Path
import sys

import numpy as np

from .layout import column_size, figure_size, panel_labels, save_figure
from .comparison import share_color_scale
from .export import save_batch
from .style import PALETTE, publication_style


def build_demo(seed: int = 42):
    """Build an illustrative 3-panel figure; no external data are read."""
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(seed)
    x = np.linspace(0, 12, 9)
    n = 12
    trials_a = np.exp(-x / 8)[None, :] + rng.normal(0, .045, (n, x.size))
    trials_b = np.exp(-x / 12)[None, :] + rng.normal(0, .045, (n, x.size))
    xx = np.linspace(.12, .91, 32)
    yy = .08 + .83 * xx + rng.normal(0, .08, xx.size)
    phase = np.linspace(-2, 2, 120)
    t = np.linspace(0, 10, 140)
    field = np.exp(-((phase[:, None] - .65 * np.sin(t / 2)) / .48) ** 2)

    with publication_style():
        fig = plt.figure(figsize=figure_size(180, 138), layout="constrained")
        gs = fig.add_gridspec(2, 2, height_ratios=(1, .96))
        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        ax3 = fig.add_subplot(gs[1, :])
        for values, label, color, marker, linestyle in (
            (trials_a, "Series A", PALETTE[0], "o", "-"),
            (trials_b, "Series B", PALETTE[1], "s", "--"),
        ):
            ax1.errorbar(x, values.mean(axis=0), yerr=values.std(axis=0, ddof=1),
                         color=color, marker=marker, linestyle=linestyle,
                         capsize=2, elinewidth=.8, label=label)
        ax1.set(xlabel="Time (arbitrary units)", ylabel="Normalized response",
                title="Mean ± sample SD (n = 12)", ylim=(0.12, 1.16))
        ax1.legend(loc="upper right")
        ax2.scatter(xx, yy, color=PALETTE[0], marker="o", s=19,
                    alpha=.85, linewidths=.3, edgecolors="white",
                    label="Synthetic pairs")
        ax2.plot([0, 1], [0, 1], linestyle="--", color=PALETTE[-1], label="1:1 line", linewidth=1)
        ax2.set(xlabel="Reference value", ylabel="Comparison value",
                title="Synthetic comparison", xlim=(0, 1), ylim=(0, 1))
        ax2.set_aspect("equal", adjustable="box")
        ax2.legend(loc="lower right")
        im = ax3.pcolormesh(t, phase, field, shading="auto", cmap="viridis", vmin=0, vmax=1)
        ax3.set(xlabel="Time (arbitrary units)", ylabel="Coordinate (a.u.)",
                title="Illustrative evolving field")
        fig.colorbar(im, ax=ax3, label="Normalized intensity", pad=.02)
        panel_labels([ax1, ax2, ax3])
        return fig


def build_gallery(seed: int = 42):
    """Three standalone generic figures with entirely synthetic data."""
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(seed)
    t = np.linspace(0, 120, 121)
    z = np.linspace(0, 5, 81)
    ridge = 1.5 + .6 * np.sin(t / 30)
    field = np.exp(-((z[:, None] - ridge[None, :]) / .42) ** 2)
    with publication_style():
        height, ax = plt.subplots(figsize=column_size("single", 75), layout="constrained")
        im = ax.pcolormesh(t, z, field, cmap="viridis", vmin=0, vmax=1, shading="auto")
        ax.set(xlabel="Elapsed time (min)", ylabel="Height (km)", title="Synthetic field")
        height.colorbar(im, ax=ax, label="Intensity (a.u.)")

        scatter, ax = plt.subplots(figsize=column_size("single", 80), layout="constrained")
        x = rng.uniform(.1, .9, 40)
        y = .1 + .8*x + rng.normal(0, .05, x.size)
        ax.scatter(x, y, color=PALETTE[0], alpha=.8, label="Synthetic pairs")
        ax.plot([0, 1], [0, 1], color=PALETTE[-1], linestyle="--", label="1:1")
        ax.set(xlabel="Reference (a.u.)", ylabel="Comparison (a.u.)", xlim=(0, 1), ylim=(0, 1))
        ax.set_aspect("equal", adjustable="box")
        ax.legend()

        heatmap, axes = plt.subplots(1, 2, figsize=column_size("double", 65), layout="constrained")
        xgrid = np.linspace(-2, 2, 60)
        ygrid = np.linspace(-2, 2, 60)
        xmat, ymat = np.meshgrid(xgrid, ygrid)
        images = []
        for ax, offset in zip(axes, (-.5, .5)):
            values = np.exp(-((xmat - offset)**2 + ymat**2))
            images.append(ax.pcolormesh(xgrid, ygrid, values, shading="auto"))
            ax.set(xlabel="x (a.u.)", ylabel="y (a.u.)")
            ax.set_aspect("equal")
        share_color_scale(images, vmin=0, vmax=1, cmap="viridis")
        heatmap.colorbar(images[0], ax=list(axes), label="Intensity (a.u.)")
        panel_labels(axes)
    return {"time_height": height, "scatter": scatter, "heatmap": heatmap}


def _print_path(path):
    try:
        print(path)
    except UnicodeEncodeError:
        stream = sys.stdout
        encoding = stream.encoding or "ascii"
        stream.write((str(path) + "\n").encode(encoding, errors="backslashreplace").decode(encoding))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("outputs"), help="output directory")
    parser.add_argument("--seed", type=int, default=42, help="synthetic data seed")
    parser.add_argument("--dpi", type=int, default=300, help="PNG resolution")
    parser.add_argument("--formats", nargs="+", choices=("png", "pdf", "svg"),
                        default=("png", "pdf", "svg"))
    parser.add_argument("--gallery", action="store_true", help="render three standalone synthetic examples")
    parser.add_argument("--no-overwrite", action="store_true", help="refuse existing target files")
    parser.add_argument("--metadata", action="store_true", help="write local JSON export records")
    parser.add_argument("--svg-text", choices=("none", "path"), help="editable SVG text or outlined glyphs")
    args = parser.parse_args(argv)
    if args.seed < 0:
        parser.error("--seed must be a nonnegative integer")
    if args.dpi <= 0:
        parser.error("--dpi must be a positive integer")
    if len(set(args.formats)) != len(args.formats):
        parser.error("--formats must not repeat")
    import matplotlib.pyplot as plt
    # Retain font export settings, which are consulted at save time.
    with publication_style():
        figs = build_gallery(args.seed) if args.gallery else {"synthetic_panels": build_demo(args.seed)}
        try:
            outputs = save_batch(
                [(fig, args.out / name) for name, fig in figs.items()],
                formats=args.formats, dpi=args.dpi, overwrite=not args.no_overwrite,
                metadata=args.metadata, svg_text=args.svg_text,
            )
            for paths in outputs:
                for path in paths:
                    _print_path(path)
        except (OSError, ValueError) as exc:
            parser.exit(2, f"export error: {exc}\n")
        finally:
            for fig in figs.values():
                plt.close(fig)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
