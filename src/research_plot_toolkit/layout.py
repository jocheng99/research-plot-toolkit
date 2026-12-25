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


def save_figure(fig: Figure, stem: str | Path, *,
                formats: Iterable[str] = ("png", "pdf", "svg"),
                dpi: int = 300, tight: bool = False) -> list[Path]:
    """Save multiple formats to one extension-free path, creating its parent.

    PNG uses dpi; PDF/SVG preserve vector artists (rasterized artists may remain
    raster). By default no tight bounding box is applied so figure_size's exact
    physical dimensions are retained. tight=True is available for other layouts.
    Existing outputs are overwritten by design; use a new stem to preserve them.
    """
    base = Path(stem)
    if not base.name or base.suffix:
        raise ValueError("stem must be an extension-free filename")
    if isinstance(formats, str):
        raise ValueError("formats must be a sequence of format names")
    kinds = tuple(formats)
    if not kinds or any(k not in FORMATS for k in kinds):
        raise ValueError("formats must be drawn from png, pdf, svg")
    if len(set(kinds)) != len(kinds):
        raise ValueError("formats must not repeat")
    if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
        raise ValueError("dpi must be a positive integer")
    base.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for kind in kinds:
        path = base.with_suffix(f".{kind}")
        # Matplotlib interprets bbox_inches=None via rcParams; force a fixed
        # bounding box unless the caller opts into tight cropping.
        with mpl.rc_context({"savefig.bbox": "tight" if tight else None}):
            fig.savefig(path, format=kind, dpi=dpi)
        paths.append(path)
    return paths
