"""Explicit helpers for comparable panels. No change to underlying data."""

import math

from matplotlib.colors import Normalize
import numpy as np


def share_color_scale(mappables, *, vmin=None, vmax=None, cmap=None):
    """Assign a common linear Normalize and colormap to the supplied artists.

    Missing limits come from finite, unmasked values across all artists.
    This is deliberately a linear comparison, not a log or robust estimator.
    Pass both limits explicitly for fixed-range comparisons. Constant ranges
    require explicit distinct limits.
    """
    artists = list(mappables)
    if not artists:
        raise ValueError("at least one mappable is required")
    if vmin is None or vmax is None:
        ranges = []
        for artist in artists:
            array = artist.get_array()
            if array is not None:
                finite = np.ma.masked_invalid(np.ma.asarray(array)).compressed()
                if finite.size:
                    ranges.append((float(finite.min()), float(finite.max())))
        if not ranges:
            raise ValueError("no finite data; provide both limits explicitly")
        if vmin is None:
            vmin = min(lo for lo, _ in ranges)
        if vmax is None:
            vmax = max(hi for _, hi in ranges)
    if not all(math.isfinite(value) for value in (vmin, vmax)) or vmin >= vmax:
        raise ValueError("color limits must be finite with vmin < vmax")
    norm = Normalize(vmin=float(vmin), vmax=float(vmax))
    chosen_cmap = artists[0].get_cmap() if cmap is None else cmap
    # Validate the named colormap before mutation.
    import matplotlib as mpl
    chosen_cmap = mpl.colormaps.get_cmap(chosen_cmap)
    for artist in artists:
        artist.set_norm(norm)
        artist.set_cmap(chosen_cmap)
    return norm


def align_axis_limits(axes, *, x=False, y=True):
    """Unify existing limits without changing data; preserve axis direction.

    Axes must use matching scale and direction. Default aligns y only.
    """
    panels = list(axes)
    if not panels or not (x or y):
        raise ValueError("provide axes and select x and/or y")
    changes = {}
    for axis, enabled in (("x", x), ("y", y)):
        if not enabled:
            continue
        limits = [getattr(ax, f"get_{axis}lim")() for ax in panels]
        scales = {getattr(ax, f"get_{axis}scale")() for ax in panels}
        directions = {lo > hi for lo, hi in limits}
        if len(scales) != 1 or len(directions) != 1:
            raise ValueError("axes must share scale and direction")
        lo = min(min(pair) for pair in limits)
        hi = max(max(pair) for pair in limits)
        changes[axis] = (hi, lo) if directions.pop() else (lo, hi)
    for axis, lim in changes.items():
        for ax in panels:
            getattr(ax, f"set_{axis}lim")(lim)
    return changes


def shared_legend(fig, axes, **kwargs):
    """Collect unique nonprivate labels in first-seen order into fig.legend.

    Per-axis legends are not removed; callers control those explicitly.
    """
    unique = {}
    for ax in axes:
        handles, labels = ax.get_legend_handles_labels()
        for handle, label in zip(handles, labels):
            if label and not label.startswith("_"):
                unique.setdefault(label, handle)
    if not unique:
        raise ValueError("no labelled artists found")
    return fig.legend(list(unique.values()), list(unique), **kwargs)
