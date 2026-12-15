import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.self_bias import check_saturation, solve_self_bias_qpoint


class TestSelfBias(unittest.TestCase):
    def test_normal_case_ac02(self):
        result = solve_self_bias_qpoint(
            idss_ma=8.0, vp_v=-4.0, vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0
        )
        self.assertAlmostEqual(result["idq_ma"], 2.0, places=3)
        self.assertAlmostEqual(result["vgsq_v"], -2.0, places=3)
        self.assertAlmostEqual(result["vdsq_v"], 9.0, places=3)
        is_sat, _ = check_saturation(result["vdsq_v"], result["vgsq_v"], -4.0)
        self.assertTrue(is_sat)

    def test_low_vdd_warning_case_ac03(self):
        result = solve_self_bias_qpoint(
            idss_ma=8.0, vp_v=-4.0, vdd_v=6.0, rd_kohm=2.0, rs_kohm=1.0
        )
        self.assertAlmostEqual(result["idq_ma"], 2.0, places=3)
        self.assertAlmostEqual(result["vgsq_v"], -2.0, places=3)
        self.assertAlmostEqual(result["vdsq_v"], 0.0, places=3)
        is_sat, msg = check_saturation(result["vdsq_v"], result["vgsq_v"], -4.0)
        self.assertFalse(is_sat)
        self.assertIn("WARNING", msg.upper())

    def test_rs_zero_gives_vgs_zero(self):
        result = solve_self_bias_qpoint(
            idss_ma=8.0, vp_v=-4.0, vdd_v=15.0, rd_kohm=2.0, rs_kohm=0.0
        )
        self.assertAlmostEqual(result["vgsq_v"], 0.0, places=6)
        self.assertAlmostEqual(result["idq_ma"], 8.0, places=6)
        self.assertAlmostEqual(result["vdsq_v"], -1.0, places=6)  # 15 - 8*2

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            solve_self_bias_qpoint(8.0, -4.0, 0.0, 2.0, 1.0)  # VDD <= 0
        with self.assertRaises(ValueError):
            solve_self_bias_qpoint(8.0, -4.0, 15.0, -1.0, 1.0)  # RD < 0
        with self.assertRaises(ValueError):
            solve_self_bias_qpoint(8.0, -4.0, 15.0, 2.0, -1.0)  # RS < 0

    def test_very_large_rs_still_has_valid_root_near_vp(self):
        # Large RS pushes Q-point near cutoff but a valid root in [VP, 0] still exists.
        result = solve_self_bias_qpoint(
            idss_ma=8.0, vp_v=-4.0, vdd_v=15.0, rd_kohm=1.0, rs_kohm=100000.0
        )
        self.assertTrue(-4.0 <= result["vgsq_v"] <= 0.0)
        self.assertTrue(result["idq_ma"] >= 0.0)
        self.assertAlmostEqual(result["vgsq_v"], -4.0, places=1)


if __name__ == "__main__":
    unittest.main()
