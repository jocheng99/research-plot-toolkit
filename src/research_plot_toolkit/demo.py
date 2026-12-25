"""Reproducible example figures based entirely on synthetic data."""

import argparse
from pathlib import Path

import numpy as np

from .layout import figure_size, panel_labels, save_figure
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("outputs"), help="output directory")
    parser.add_argument("--seed", type=int, default=42, help="synthetic data seed")
    parser.add_argument("--dpi", type=int, default=300, help="PNG resolution")
    parser.add_argument("--formats", nargs="+", choices=("png", "pdf", "svg"),
                        default=("png", "pdf", "svg"))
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
        fig = build_demo(args.seed)
        try:
            for path in save_figure(fig, args.out / "synthetic_panels", formats=args.formats, dpi=args.dpi):
                print(path)
        finally:
            plt.close(fig)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
