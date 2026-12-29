"""Physical sizing, panel labeling, and explicit figure export."""

from collections.abc import Iterable
from pathlib import Path
import math

import matplotlib as mpl

from matplotlib.axes import Axes
from matplotlib.figure import Figure

MM_PER_INCH = 25.4
FORMATS = {"png", "pdf", "svg"}


def figure_size(width_mm: float, height_mm: float) -> tuple[float, float]:
    """Convert intended print dimensions in millimeters to inches."""
    if not all(math.isfinite(x) and x > 0 for x in (width_mm, height_mm)):
        raise ValueError("figure dimensions must be finite and positive")
    return width_mm / MM_PER_INCH, height_mm / MM_PER_INCH


def _alphabetic(index: int) -> str:
    out = ""
    n = index + 1
    while n:
        n, rem = divmod(n - 1, 26)
        out = chr(ord("a") + rem) + out
    return out


def panel_labels(axes: Iterable[Axes], *, start: int = 0,
                 x: float = 0.02, y: float = 0.98) -> list:
    """Label axes (a), (b), … inside their top-left corner.

    Input is a flat sequence in reading order (e.g. axes.flat).
    Skip colorbar axes if passing a figure's axes list. Position is configurable
    for data that occupies the default region.
    """
    if isinstance(start, bool) or not isinstance(start, int) or start < 0:
        raise ValueError("start must be a nonnegative integer")
    return [ax.text(x, y, f"({_alphabetic(i)})", transform=ax.transAxes,
                    ha="left", va="top", fontweight="bold", zorder=10,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": .92, "pad": 1.5})
            for i, ax in enumerate(axes, start)]


COLUMN_WIDTHS_MM = {"single": 89.0, "double": 180.0}


def column_size(columns: str = "single", height_mm: float = 65.0, *,
                width_mm: float | None = None) -> tuple[float, float]:
    """Convenient starting widths, not specific journal requirements.

    Use columns="custom" with width_mm, or figure_size for arbitrary dimensions.
    """
    if columns == "custom":
        if width_mm is None:
            raise ValueError("custom columns require width_mm")
        width = width_mm
    else:
        if columns not in COLUMN_WIDTHS_MM or width_mm is not None:
            raise ValueError("choose single, double, or custom with width_mm")
        width = COLUMN_WIDTHS_MM[columns]
    return figure_size(width, height_mm)


# Preserve imports from research_plot_toolkit.layout used by older callers.
from .export import save_figure  # noqa: E402
