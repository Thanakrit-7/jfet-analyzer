import os
import sys
import unittest

# Allow running from project root: python -m unittest tests.test_jfet_model
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.jfet_model import generate_transfer_curve, shockley_id


class TestJFETTransferCharacteristic(unittest.TestCase):
    def test_shockley_at_vgs_zero_returns_idss(self):
        self.assertAlmostEqual(shockley_id(vgs_v=0.0, idss_ma=8.0, vp_v=-4.0), 8.0)

    def test_shockley_midpoint(self):
        # ID = 8 * (1 - (-2)/(-4))^2 = 8 * (0.5)^2 = 2.0 mA
        self.assertAlmostEqual(shockley_id(vgs_v=-2.0, idss_ma=8.0, vp_v=-4.0), 2.0)

    def test_cutoff_at_or_below_vp_returns_zero(self):
        self.assertAlmostEqual(shockley_id(vgs_v=-4.0, idss_ma=8.0, vp_v=-4.0), 0.0)
        self.assertAlmostEqual(shockley_id(vgs_v=-5.0, idss_ma=8.0, vp_v=-4.0), 0.0)

    def test_reject_invalid_idss(self):
        with self.assertRaises(ValueError):
            shockley_id(vgs_v=-1.0, idss_ma=0.0, vp_v=-4.0)

    def test_reject_invalid_vp(self):
        with self.assertRaises(ValueError):
            shockley_id(vgs_v=-1.0, idss_ma=8.0, vp_v=0.0)
        with self.assertRaises(ValueError):
            shockley_id(vgs_v=-1.0, idss_ma=8.0, vp_v=4.0)

    def test_generate_transfer_curve_range_and_values(self):
        vgs_values, id_values = generate_transfer_curve(idss_ma=8.0, vp_v=-4.0, points=5)
        self.assertEqual(len(vgs_values), 5)
        self.assertEqual(len(id_values), 5)
        self.assertAlmostEqual(vgs_values[0], -4.0)
        self.assertAlmostEqual(vgs_values[-1], 0.0)
        self.assertAlmostEqual(id_values[0], 0.0)
        self.assertAlmostEqual(id_values[-1], 8.0)
        self.assertTrue(all(id_val >= 0 for id_val in id_values))


if __name__ == "__main__":
    unittest.main()
