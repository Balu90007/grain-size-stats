import unittest

from grain_size_stats import (
    folk_ward,
    folk_ward_from_distribution,
    mm_to_phi,
    percentiles_from_distribution,
    phi_percentile,
    phi_to_mm,
)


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


class TestDistribution(unittest.TestCase):
    # Uniform in phi over 0-4: percentile p sits at phi = 4p/100 exactly.
    UNIFORM = [(0, 1, 25), (1, 2, 25), (2, 3, 25), (3, 4, 25)]

    def test_uniform_percentiles_known(self):
        pct = percentiles_from_distribution(self.UNIFORM)
        for got, want in zip(pct.as_tuple(),
                             (0.2, 0.64, 1.0, 2.0, 3.0, 3.36, 3.8)):
            self.assertAlmostEqual(got, want)

    def test_uniform_folk_ward_symmetric(self):
        r = folk_ward_from_distribution(self.UNIFORM)
        self.assertAlmostEqual(r.mean_phi, 2.0)
        self.assertAlmostEqual(r.skewness, 0.0)

    def test_weights_are_relative_and_order_free(self):
        shuffled_grams = [(2, 3, 2.5), (0, 1, 2.5), (3, 4, 2.5), (1, 2, 2.5)]
        self.assertEqual(percentiles_from_distribution(shuffled_grams),
                         percentiles_from_distribution(self.UNIFORM))

    def test_interpolation_inside_unequal_class(self):
        # Half the weight in 0-1 phi, half in 1-3 phi: phi75 is halfway
        # through the second class in cumulative terms -> phi 2.
        classes = [(0, 1, 50), (1, 3, 50)]
        self.assertAlmostEqual(phi_percentile(classes, 50), 1.0)
        self.assertAlmostEqual(phi_percentile(classes, 75), 2.0)
        self.assertAlmostEqual(phi_percentile(classes, 0), 0.0)
        self.assertAlmostEqual(phi_percentile(classes, 100), 3.0)

    def test_gap_returns_fine_edge_below_gap(self):
        classes = [(0, 1, 50), (2, 3, 50)]
        self.assertAlmostEqual(phi_percentile(classes, 50), 1.0)

    def test_invalid_distributions(self):
        for bad in ([], [(0, 1, 0)], [(0, 1, -1)], [(1, 1, 10)],
                    [(2, 1, 10)], [(0, 2, 10), (1, 3, 10)]):
            with self.assertRaises(ValueError):
                percentiles_from_distribution(bad)
        with self.assertRaises(ValueError):
            phi_percentile(self.UNIFORM, 101)


if __name__ == "__main__":
    unittest.main()
