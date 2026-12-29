import tempfile
import unittest
from pathlib import Path

from grain_size_stats import folk_ward, mm_to_phi, phi_to_mm
from grain_size_stats.cli import main


class TestConversion(unittest.TestCase):
    def test_phi_mm(self):
        self.assertAlmostEqual(phi_to_mm(0), 1.0)
        self.assertAlmostEqual(phi_to_mm(1), 0.5)
        self.assertAlmostEqual(mm_to_phi(0.0625), 4.0)
        self.assertAlmostEqual(mm_to_phi(phi_to_mm(2.3)), 2.3)


class TestFolkWard(unittest.TestCase):
    def test_symmetric_sample(self):
        # Symmetric percentiles around phi50=2 -> skewness 0
        r = folk_ward(0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5)
        self.assertAlmostEqual(r.mean_phi, 2.0)
        self.assertAlmostEqual(r.skewness, 0.0)
        self.assertAlmostEqual(r.sorting_phi, 0.5 + 3.0 / 6.6)
        self.assertAlmostEqual(r.kurtosis, 3.0 / 2.44)
        self.assertEqual(r.mean_class, "fine sand")
        self.assertEqual(r.skewness_class, "near symmetrical")

    def test_fine_skewed(self):
        r = folk_ward(1.0, 1.6, 1.9, 2.2, 2.8, 3.2, 4.2)
        self.assertGreater(r.skewness, 0)

    def test_invalid_order(self):
        with self.assertRaises(ValueError):
            folk_ward(3, 2, 2, 2, 2, 2, 2)


class TestPlot(unittest.TestCase):
    def test_stats_plot_writes_png(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib not installed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "curve.png"
            rc = main([
                "stats",
                "--phi5", "0.8", "--phi16", "1.3", "--phi25", "1.6",
                "--phi50", "2.0", "--phi75", "2.4", "--phi84", "2.7",
                "--phi95", "3.4", "--plot", str(out),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
