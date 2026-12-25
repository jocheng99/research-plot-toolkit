import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from research_plot_toolkit import figure_size, panel_labels, publication_style, save_figure
from research_plot_toolkit.demo import build_demo, main


class ToolkitTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_size(self):
        self.assertEqual(figure_size(25.4, 50.8), (1, 2))
        for value in (0, -1, math.inf, math.nan):
            with self.assertRaises(ValueError):
                figure_size(value, 100)

    def test_style_is_scoped(self):
        original = matplotlib.rcParams["font.size"]
        with publication_style(font_size=11):
            self.assertEqual(matplotlib.rcParams["font.size"], 11)
        self.assertEqual(matplotlib.rcParams["font.size"], original)

    def test_style_restored_on_error(self):
        original = matplotlib.rcParams["font.size"]
        with self.assertRaises(RuntimeError):
            with publication_style(font_size=13):
                raise RuntimeError("sentinel")
        self.assertEqual(matplotlib.rcParams["font.size"], original)

    def test_labels(self):
        fig, axes = plt.subplots(1, 2)
        texts = panel_labels(axes, start=25)
        self.assertEqual([x.get_text() for x in texts], ["(z)", "(aa)"])

    def test_export(self):
        fig, ax = plt.subplots(figsize=(2, 1.5))
        ax.plot([0, 1], [0, 1])
        with TemporaryDirectory() as tmp:
            with matplotlib.rc_context({"savefig.bbox": "tight"}):
                files = save_figure(fig, Path(tmp) / "nested" / "panel", dpi=100)
            self.assertEqual([p.suffix for p in files], [".png", ".pdf", ".svg"])
            with Image.open(files[0]) as png:
                self.assertEqual(png.size, (200, 150))
            self.assertTrue(files[1].read_bytes().startswith(b"%PDF"))
            self.assertIn("<svg", files[2].read_text())
            with self.assertRaises(ValueError):
                save_figure(fig, Path(tmp) / "bad.png")
            with self.assertRaises(ValueError):
                save_figure(fig, Path(tmp) / "bad", formats=("gif",))

    def test_demo_repeatability(self):
        a, b, c = build_demo(7), build_demo(7), build_demo(8)
        get_y = lambda f: f.axes[0].lines[0].get_ydata()
        np.testing.assert_array_equal(get_y(a), get_y(b))
        self.assertFalse(np.array_equal(get_y(a), get_y(c)))

    def test_cli(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(main(["--out", tmp, "--dpi", "100", "--formats", "png", "svg"]), 0)
            for suffix in ("png", "svg"):
                self.assertGreater((Path(tmp) / f"synthetic_panels.{suffix}").stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
