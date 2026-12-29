"""Regression tests for v0.2's public helpers and CLI."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from research_plot_toolkit import (
    align_axis_limits, column_size, figure_size, font_report,
    publication_style, pdf_font_report, save_batch, save_figure, select_font_families,
    share_color_scale, shared_legend,
)
from research_plot_toolkit.demo import main


class NewToolkitTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_presets(self):
        self.assertEqual(column_size("single", 70), figure_size(89, 70))
        self.assertEqual(column_size("double", 90), figure_size(180, 90))
        self.assertEqual(column_size("custom", 40, width_mm=120), figure_size(120, 40))
        for kwargs in ({"columns": "invalid"}, {"columns": "custom"}, {"width_mm": 100}):
            with self.assertRaises(ValueError):
                column_size(**kwargs)

    def test_available_fonts_and_advisory(self):
        selected = select_font_families(["definitely-no-such-font"], cjk=True)
        self.assertIn("DejaVu Sans", selected)
        report = font_report(["DejaVu Sans", "definitely-no-such-font"], "ABC")
        self.assertEqual(report["installed"], ["DejaVu Sans"])
        self.assertEqual(report["missing"], ["definitely-no-such-font"])
        self.assertEqual(report["uncovered_characters"], [])
        self.assertEqual(font_report([], "A")["uncovered_characters"], ["A"])
        before = matplotlib.rcParams["font.family"][:]
        with publication_style(font_family=selected):
            self.assertEqual(matplotlib.rcParams["font.family"], selected)
        self.assertEqual(matplotlib.rcParams["font.family"], before)

    def test_pdf_embedding_optional_checker(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        with patch("research_plot_toolkit.fonts.shutil.which", return_value=None):
            self.assertIsNone(pdf_font_report("missing.pdf")["all_embedded"])
        sample = ("name type encoding emb sub uni object ID\n" 
                  "----------------------------------------\n"
                  "ABCD+Example CID TrueType Identity-H yes yes yes 8 0\n"
                  "Helvetica Type 1 WinAnsi no no no 9 0\n")
        with patch("research_plot_toolkit.fonts.shutil.which", return_value="pdffonts"), \
             patch("research_plot_toolkit.fonts.subprocess.run", return_value=SimpleNamespace(stdout=sample)):
            info = pdf_font_report("generated.pdf")
        self.assertFalse(info["all_embedded"])
        self.assertTrue(info["fonts"][0]["embedded"])

    def test_shared_color_scale_ignores_masked_and_nonfinite(self):
        fig, axes = plt.subplots(1, 2)
        values = np.ma.array([[1., 999.], [np.nan, 2.]], mask=[[0, 1], [0, 0]])
        a = axes[0].imshow(values)
        b = axes[1].imshow([[3., 4.]])
        norm = share_color_scale([a, b], cmap="viridis")
        self.assertEqual((norm.vmin, norm.vmax), (1., 4.))
        self.assertIs(a.norm, b.norm)
        self.assertEqual(a.get_cmap().name, b.get_cmap().name)
        self.assertEqual(a.get_array()[0, 0], 1.)
        self.assertTrue(a.get_array().mask[0, 1])
        with self.assertRaises(ValueError):
            share_color_scale([a, b], vmin=5, vmax=2)

    def test_shared_axes_and_legend(self):
        fig, axes = plt.subplots(1, 2)
        axes[0].plot([0, 1], [0, 1], label="same")
        axes[1].plot([1, 2], [1, 2], label="same")
        axes[1].plot([1, 2], [2, 3], label="other")
        axes[0].set_ylim(1, 0)
        axes[1].set_ylim(3, 1)
        limits = align_axis_limits(axes, y=True)
        self.assertEqual(limits["y"], (3, 0))
        self.assertEqual(axes[0].get_ylim(), axes[1].get_ylim())
        legend = shared_legend(fig, axes)
        self.assertEqual([item.get_text() for item in legend.get_texts()], ["same", "other"])

    def test_axis_mismatch_refused_before_mutation(self):
        fig, axes = plt.subplots(1, 2)
        axes[1].set_yscale("log")
        before = axes[0].get_xlim()
        with self.assertRaises(ValueError):
            align_axis_limits(axes, x=True, y=True)
        self.assertEqual(axes[0].get_xlim(), before)

    def test_safe_export_and_provenance(self):
        fig, ax = plt.subplots(figsize=(2, 1.5))
        ax.plot([0, 1])
        with TemporaryDirectory() as temp:
            stem = Path(temp)/"figure"
            with publication_style():
                paths = save_figure(fig, stem, dpi=100, metadata=True,
                                    overwrite=False, svg_text="path")
            self.assertEqual([path.suffix for path in paths], [".png", ".pdf", ".svg"])
            info = json.loads(stem.with_suffix(".json").read_text(encoding="utf-8"))
            self.assertEqual(info["toolkit_version"], "0.2.0")
            self.assertEqual(info["font_policy"]["svg_fonttype"], "path")
            self.assertEqual(info["font_policy"]["pdf_fonttype"], 42)
            self.assertTrue(info["outputs"][0]["matches_requested_size"])
            self.assertTrue(info["outputs"][2]["matches_requested_size"])
            pdf_fonts = info["outputs"][1]["pdf_fonts"]
            if pdf_fonts["status"] == "checked":
                self.assertTrue(pdf_fonts["all_embedded"])
            self.assertNotIn(temp, json.dumps(info))
            before = paths[0].read_bytes()
            with self.assertRaises(FileExistsError):
                save_figure(fig, stem, formats=("png",), overwrite=False)
            self.assertEqual(paths[0].read_bytes(), before)
            self.assertIn("<path", paths[2].read_text(encoding="utf-8"))

    def test_batch_preflight_is_global(self):
        a, _ = plt.subplots()
        b, _ = plt.subplots()
        with TemporaryDirectory() as temp:
            p = Path(temp)
            (p/"existing.png").write_bytes(b"untouched")
            with self.assertRaises(FileExistsError):
                save_batch([(a, p/"first"), (b, p/"existing")], formats=("png",))
            self.assertFalse((p/"first.png").exists())
            self.assertEqual((p/"existing.png").read_bytes(), b"untouched")
            with self.assertRaises(ValueError):
                save_batch([(a, p/"dupe"), (b, p/"dupe")])
            self.assertFalse((p/"dupe.png").exists())

    def test_render_failure_precedes_publication(self):
        from unittest.mock import patch
        fig, _ = plt.subplots()
        with TemporaryDirectory() as temp:
            stem = Path(temp)/"figure"
            original = fig.savefig
            def fail_on_pdf(path, *args, **kwargs):
                if kwargs["format"] == "pdf":
                    raise OSError("simulated render failure")
                return original(path, *args, **kwargs)
            with patch.object(fig, "savefig", side_effect=fail_on_pdf):
                with self.assertRaises(OSError):
                    save_figure(fig, stem, overwrite=False)
            self.assertFalse(stem.with_suffix(".png").exists())

    def test_gallery_entrypoint(self):
        with TemporaryDirectory() as temp:
            result = main(["--gallery", "--out", temp, "--formats", "png",
                           "--metadata", "--no-overwrite", "--dpi", "90"])
            self.assertEqual(result, 0)
            for stem in ("time_height", "scatter", "heatmap"):
                self.assertGreater((Path(temp)/f"{stem}.png").stat().st_size, 0)
                data = json.loads((Path(temp)/f"{stem}.json").read_text(encoding="utf-8"))
                self.assertTrue(data["outputs"][0]["matches_requested_size"])


if __name__ == "__main__":
    unittest.main()
