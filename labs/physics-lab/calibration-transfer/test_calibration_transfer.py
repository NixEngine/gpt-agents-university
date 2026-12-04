import unittest
from fractions import Fraction

from calibration_transfer import (
    affine_response,
    deming_regression,
    distinct_level_rank,
    fit_affine_exact,
    hysteresis_profile,
    inverse_affine,
    max_nonlinearity,
    quantize_half_even,
)


class CalibrationTransferTests(unittest.TestCase):
    def test_exact_affine_fit_recovers_gain_and_offset(self):
        x = [Fraction(0), Fraction(10), Fraction(20), Fraction(30)]
        y = [affine_response(v, Fraction(24, 25), Fraction(7, 2)) for v in x]
        fit = fit_affine_exact(x, y)
        self.assertEqual(fit["gain"], Fraction(24, 25))
        self.assertEqual(fit["offset"], Fraction(7, 2))
        self.assertEqual(fit["sse"], Fraction(0))

    def test_single_stimulus_level_cannot_identify_gain_and_offset(self):
        self.assertEqual(distinct_level_rank([Fraction(127)] * 20), 1)
        with self.assertRaises(ValueError):
            fit_affine_exact([Fraction(127)] * 3, [Fraction(126)] * 3)

    def test_two_distinct_levels_identify_affine_model(self):
        self.assertEqual(distinct_level_rank([Fraction(120), Fraction(127)]), 2)

    def test_inverse_affine_recovers_reference(self):
        displayed = affine_response(Fraction(127), Fraction(24, 25), Fraction(7, 2))
        self.assertEqual(
            inverse_affine(displayed, Fraction(24, 25), Fraction(7, 2)),
            Fraction(127),
        )

    def test_nonlinearity_is_residual_from_reference_line(self):
        result = max_nonlinearity(
            [Fraction(0), Fraction(10), Fraction(20)],
            [Fraction(0), Fraction(11), Fraction(20)],
            gain=Fraction(1),
            offset=Fraction(0),
        )
        self.assertEqual(result["max_abs_error"], Fraction(1))
        self.assertEqual(result["at_reference"], Fraction(10))

    def test_hysteresis_compares_opposite_directions(self):
        ascending = {
            Fraction(0): Fraction(0),
            Fraction(10): Fraction(10),
            Fraction(20): Fraction(20),
        }
        descending = {
            Fraction(20): Fraction(20),
            Fraction(10): Fraction(21, 2),
            Fraction(0): Fraction(0),
        }
        result = hysteresis_profile(ascending, descending)
        self.assertEqual(result["max_abs_width"], Fraction(1, 2))
        self.assertEqual(result["at_reference"], Fraction(10))

    def test_quantization_uses_half_even(self):
        self.assertEqual(
            quantize_half_even(Fraction(12645, 100), Fraction(1, 10)),
            Fraction(1264, 10),
        )
        self.assertEqual(
            quantize_half_even(Fraction(12655, 100), Fraction(1, 10)),
            Fraction(1266, 10),
        )

    def test_deming_handles_error_in_both_axes(self):
        fit = deming_regression(
            [0.0, 1.1, 1.9, 3.2, 3.9, 5.1],
            [1.0, 3.0, 5.1, 7.0, 9.2, 11.1],
            variance_ratio=1.0,
        )
        self.assertAlmostEqual(fit["gain"], 2.0, delta=0.12)
        self.assertAlmostEqual(fit["offset"], 1.0, delta=0.25)

    def test_deming_rejects_zero_covariance(self):
        with self.assertRaises(ValueError):
            deming_regression([1.0, 1.0, 1.0], [1.0, 2.0, 3.0], 1.0)

    def test_zero_gain_cannot_be_inverted(self):
        with self.assertRaises(ZeroDivisionError):
            inverse_affine(Fraction(1), Fraction(0), Fraction(0))


if __name__ == "__main__":
    unittest.main()
