"""Font discovery and advisory glyph coverage; no downloads or font-file exports."""

from collections.abc import Iterable
from pathlib import Path
import shutil
import subprocess

from matplotlib import font_manager
from matplotlib.ft2font import FT2Font

CJK_FALLBACKS = (
    "Noto Sans CJK SC", "Source Han Sans SC", "Noto Sans SC",
    "Microsoft YaHei", "SimHei", "PingFang SC", "WenQuanYi Zen Hei",
)


def _names(families: Iterable[str]) -> list[str]:
    if isinstance(families, str):
        return [families]
    names = list(families)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("font families must be nonempty strings")
    return names


def _installed():
    result = {}
    for entry in font_manager.fontManager.ttflist:
        # Prefer a normal-weight regular face for coverage advice.
        key = entry.name.casefold()
        if key not in result or (
            entry.style == "normal" and entry.weight in (400, "normal", "regular")
        ):
            result[key] = entry
    return result


def select_font_families(
    preferred: Iterable[str] = ("DejaVu Sans",), *,
    cjk: bool = False,
) -> list[str]:
    """Return available family names in priority order; fall back to DejaVu Sans.

    No fonts are installed, and CJK coverage is not guaranteed. Use
    font_report with representative characters before export.
    """
    names = _names(preferred)
    if cjk:
        names += list(CJK_FALLBACKS)
    names += ["DejaVu Sans"]
    installed = _installed()
    chosen = []
    for name in names:
        found = installed.get(name.casefold())
        if found and found.name not in chosen:
            chosen.append(found.name)
    return chosen


def font_report(families: Iterable[str], text: str = "") -> dict:
    """Summarize exact family matches and approximate coverage of plain text.

    Only one installed regular face per family is inspected. This does not
    verify font shaping, mathtext, renderer fallback, or embedding in a file.
    """
    names = _names(families)
    installed = _installed()
    available, missing = [], []
    chars = {ord(ch) for ch in text if not ch.isspace()}
    covered = set()
    unreadable = []
    for name in names:
        entry = installed.get(name.casefold())
        if entry is None:
            missing.append(name)
            continue
        available.append(entry.name)
        if chars:
            try:
                covered.update(FT2Font(entry.fname).get_charmap())
            except (OSError, RuntimeError, ValueError):
                unreadable.append(entry.name)
    return {
        "installed": available,
        "missing": missing,
        "unreadable_faces": unreadable,
        "uncovered_characters": sorted(chr(code) for code in chars - covered),
    }


def pdf_font_report(path: str | Path) -> dict:
    """Inspect real PDF font embedding with optional local Poppler pdffonts.

    No dependency is required. If the executable is absent, fails, or the PDF
    uses no listed fonts (e.g. outlined text), all_embedded is None.
    """
    program = shutil.which("pdffonts")
    if program is None:
        return {"status": "tool_unavailable", "fonts": [], "all_embedded": None}
    try:
        result = subprocess.run(
            [program, str(Path(path).resolve())], capture_output=True,
            text=True, encoding="utf-8", errors="replace", check=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return {"status": "inspection_failed", "fonts": [], "all_embedded": None}
    fonts = []
    for line in result.stdout.splitlines()[2:]:
        if not line.strip():
            continue
        fields = line.rsplit(maxsplit=5)
        if len(fields) != 6 or any(value not in ("yes", "no") for value in fields[1:4]):
            return {"status": "unrecognized_output", "fonts": [], "all_embedded": None}
        fonts.append({
            "name": fields[0].split()[0],
            "embedded": fields[1] == "yes",
            "subset": fields[2] == "yes",
            "unicode_map": fields[3] == "yes",
        })
    return {
        "status": "checked" if fonts else "no_fonts_listed",
        "fonts": fonts,
        "all_embedded": all(font["embedded"] for font in fonts) if fonts else None,
    }
