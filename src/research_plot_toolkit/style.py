"""Scoped Matplotlib styling without global import-time changes."""

from contextlib import contextmanager
from collections.abc import Iterator

import matplotlib as mpl
from cycler import cycler

# A color-vision-deficiency-friendly categorical palette. Use symbols/line
# patterns as an additional channel when the figure conveys categories.
PALETTE = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#333333")


@contextmanager
def publication_style(*, font_size: float = 9.0, font_family: str | list[str] | tuple[str, ...] = "DejaVu Sans") -> Iterator[None]:
    """Apply a scoped publication style, restoring prior rcParams on exit.

    Fonts are configurable; verify actual journal requirements and installed
    fonts. This helper does not prescribe a particular journal's standard.
    """
    if not 4 <= font_size <= 32:
        raise ValueError("font_size must be between 4 and 32 pt")
    params = {
        "font.family": font_family,
        "font.size": font_size,
        "axes.labelsize": font_size,
        "axes.titlesize": font_size,
        "legend.fontsize": font_size - 1,
        "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1,
        "axes.prop_cycle": cycler(color=PALETTE),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.75,
        "lines.linewidth": 1.35,
        "lines.markersize": 4,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 0.75,
        "ytick.major.width": 0.75,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.dpi": 300,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    }
    with mpl.rc_context(params):
        yield
