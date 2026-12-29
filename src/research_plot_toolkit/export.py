"""Safe figure export and local provenance records."""

from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
import json
import math
import os
import re
import shutil
import struct
import tempfile
import xml.etree.ElementTree as ET

import matplotlib as mpl
from matplotlib.figure import Figure

_FORMATS = {"png", "pdf", "svg"}
_MM_PER_INCH = 25.4


def _settings(formats, dpi, svg_text):
    if isinstance(formats, str):
        raise ValueError("formats must be a sequence of format names")
    kinds = tuple(formats)
    if not kinds or any(k not in _FORMATS for k in kinds):
        raise ValueError("formats must be drawn from png, pdf, svg")
    if len(set(kinds)) != len(kinds):
        raise ValueError("formats must not repeat")
    if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
        raise ValueError("dpi must be a positive integer")
    if svg_text not in (None, "none", "path"):
        raise ValueError("svg_text must be none (editable text) or path")
    return kinds


def _targets(stem, kinds, metadata):
    base = Path(stem)
    if not base.name or base.suffix:
        raise ValueError("stem must be an extension-free filename")
    paths = [base.with_suffix(f".{kind}") for kind in kinds]
    if metadata:
        paths.append(base.with_suffix(".json"))
    return paths


def _check_targets(paths, overwrite):
    for path in paths:
        if path.is_symlink():
            raise ValueError(f"refusing symbolic link: {path.name}")
        if path.exists():
            if not path.is_file():
                raise ValueError(f"output is not a regular file: {path.name}")
            if not overwrite:
                raise FileExistsError(f"output exists: {path.name}")


def _size_mm(path, kind, dpi):
    """Inspect sizes in toolkit-generated files, not arbitrary documents."""
    if kind == "png":
        with path.open("rb") as fh:
            header = fh.read(24)
        width, height = struct.unpack(">II", header[16:24])
        return [width * _MM_PER_INCH / dpi, height * _MM_PER_INCH / dpi]
    if kind == "svg":
        root = ET.parse(path).getroot()
        values = [root.get("width", ""), root.get("height", "")]
        if all(value.endswith("pt") for value in values):
            return [float(value[:-2]) * _MM_PER_INCH / 72 for value in values]
        return None
    # Matplotlib's own PDF backend emits a simple, uncompressed page dictionary.
    # This is a best-effort page-size check, not a general PDF parser.
    match = re.search(rb"/MediaBox\s*\[\s*0(?:\.0+)?\s+0(?:\.0+)?\s+([0-9.]+)\s+([0-9.]+)\s*\]", path.read_bytes())
    if match:
        return [float(value) * _MM_PER_INCH / 72 for value in match.groups()]
    return None


def _provenance(fig, staged, paths, kinds, dpi, tight):
    from . import __version__
    requested = [float(value) * _MM_PER_INCH for value in fig.get_size_inches()]
    output = []
    for tmp, path, kind in zip(staged, paths, kinds):
        size = _size_mm(tmp, kind, dpi)
        tolerance = _MM_PER_INCH / dpi + 1e-6 if kind == "png" else 0.02
        item = {
            "file": path.name,
            "format": kind,
            "bytes": tmp.stat().st_size,
            "size_mm": size,
            "matches_requested_size": None if size is None else all(
                math.isclose(a, b, abs_tol=tolerance, rel_tol=0)
                for a, b in zip(size, requested)
            ),
        }
        if kind == "pdf":
            from .fonts import pdf_font_report
            item["pdf_fonts"] = pdf_font_report(tmp)
        output.append(item)
    return {
        "schema_version": 1,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "toolkit_version": __version__,
        "matplotlib_version": mpl.__version__,
        "requested_size_mm": requested,
        "dpi": dpi,
        "tight": tight,
        "font_policy": {
            "configured_family": list(mpl.rcParams["font.family"]),
            "pdf_fonttype": mpl.rcParams["pdf.fonttype"],
            "svg_fonttype": mpl.rcParams["svg.fonttype"],
            "note": "Configured policy only; optional PDF embedding inspection is listed per file. Glyph coverage and renderer fallback are not verified.",
        },
        "outputs": output,
    }


def _publish(staged, target, overwrite):
    if target.is_symlink():
        raise ValueError(f"refusing symbolic link: {target.name}")
    if overwrite:
        os.replace(staged, target)
    else:
        # Exclusive creation prevents a race with another writer. Staging
        # ensures all renderers already succeeded before publishing any file.
        with target.open("xb") as dst:
            try:
                with staged.open("rb") as src:
                    shutil.copyfileobj(src, dst)
            except OSError:
                # Leave the owned entry in place to avoid unlinking a path
                # that an external concurrent process may have replaced.
                raise


def save_figure(fig: Figure, stem: str | Path, *,
                formats: Iterable[str] = ("png", "pdf", "svg"),
                dpi: int = 300, tight: bool = False, overwrite: bool = True,
                metadata: bool = False, svg_text: str | None = None) -> list[Path]:
    """Save multiple formats to one extension-free path.

    The old default (overwrite=True) remains for compatibility. Set
    overwrite=False to refuse existing outputs. All renders are staged before
    publication. This is not a multi-file filesystem transaction: a disk
    error or concurrent writer may leave a subset of outputs.
    metadata=True also writes stem.json with dimensions and export policy.
    The returned paths contain the figure files only, in requested order.
    """
    kinds = _settings(formats, dpi, svg_text)
    paths = _targets(stem, kinds, metadata)
    _check_targets(paths, overwrite)
    paths[0].parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".research-plot-", dir=paths[0].parent) as tmpdir:
        staged = [Path(tmpdir) / path.name for path in paths]
        params = {"savefig.bbox": "tight" if tight else None}
        if svg_text is not None:
            params["svg.fonttype"] = svg_text
        with mpl.rc_context(params):
            for tmp, kind in zip(staged, kinds):
                fig.savefig(tmp, format=kind, dpi=dpi)
            if metadata:
                record = _provenance(fig, staged, paths, kinds, dpi, tight)
                staged[-1].write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        _check_targets(paths, overwrite)
        for tmp, path in zip(staged, paths):
            _publish(tmp, path, overwrite)
    return paths[:len(kinds)]


def save_batch(items, *, formats=("png", "pdf", "svg"), dpi=300,
               tight=False, overwrite=False, metadata=True, svg_text=None):
    """Export (figure, stem) pairs; preflight all names before the first render.

    Safe defaults refuse existing outputs and record provenance. Batches are
    sequential; a later renderer failure does not undo completed figures.
    """
    pairs = list(items)
    if not pairs:
        raise ValueError("provide at least one (figure, stem) pair")
    kinds = _settings(formats, dpi, svg_text)
    all_paths = []
    for fig, stem in pairs:
        if not isinstance(fig, Figure):
            raise TypeError("items must contain Matplotlib figures")
        all_paths.extend(_targets(stem, kinds, metadata))
    keys = [str(path.resolve(strict=False)).casefold() for path in all_paths]
    if len(set(keys)) != len(keys):
        raise ValueError("batch contains duplicate output paths")
    _check_targets(all_paths, overwrite)
    return [
        save_figure(fig, stem, formats=kinds, dpi=dpi, tight=tight,
                    overwrite=overwrite, metadata=metadata, svg_text=svg_text)
        for fig, stem in pairs
    ]
