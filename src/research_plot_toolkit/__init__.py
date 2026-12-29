"""Reusable, scoped styles and figure-layout helpers."""
from .style import PALETTE, publication_style
from .layout import figure_size, column_size, panel_labels, save_figure
from .export import save_batch
from .fonts import select_font_families, font_report, pdf_font_report
from .comparison import share_color_scale, align_axis_limits, shared_legend

__all__ = [
    "PALETTE", "publication_style", "figure_size", "column_size", "panel_labels",
    "save_figure", "save_batch", "select_font_families", "font_report",
    "share_color_scale", "align_axis_limits", "shared_legend", "pdf_font_report",
]
__version__ = "0.2.0"
