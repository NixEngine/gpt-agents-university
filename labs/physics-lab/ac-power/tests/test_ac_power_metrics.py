import math
import unittest

from ac_power_metrics import Harmonic, analyze_ac_waveform, synthesize_ac

class ACPowerMetricsTests(unittest.TestCase):
    def test_resistive_sine_has_unity_power_factor(self):
        v, i = synthesize_ac(
            voltage_rms=127.0,
            current_harmonics=[Harmonic(order=1, rms=1.0, phase_deg=0.0)],
        )
        m = analyze_ac_waveform(v, i, current_harmonics=[
            Harmonic(order=1, rms=1.0, phase_deg=0.0)
        ])
        self.assertAlmostEqual(m["voltage_rms_v"], 127.0, places=6)
        self.assertAlmostEqual(m["current_rms_a"], 1.0, places=6)
        self.assertAlmostEqual(m["active_power_w"], 127.0, places=6)
        self.assertAlmostEqual(m["apparent_power_va"], 127.0, places=6)
        self.assertAlmostEqual(m["total_power_factor"], 1.0, places=6)
        self.assertAlmostEqual(m["displacement_power_factor"], 1.0, places=6)
        self.assertAlmostEqual(m["distortion_factor"], 1.0, places=6)
        self.assertAlmostEqual(m["current_thd"], 0.0, places=6)

    def test_linear_lagging_load_separates_displacement_from_active_power(self):
        harmonics = [Harmonic(order=1, rms=1.0, phase_deg=-60.0)]
        v, i = synthesize_ac(voltage_rms=127.0, current_harmonics=harmonics)
        m = analyze_ac_waveform(v, i, current_harmonics=harmonics)
        self.assertAlmostEqual(m["active_power_w"], 63.5, places=5)
        self.assertAlmostEqual(m["fundamental_reactive_power_var"], 127.0 * math.sin(math.radians(60)), places=5)
        self.assertAlmostEqual(m["total_power_factor"], 0.5, places=5)
        self.assertAlmostEqual(m["displacement_power_factor"], 0.5, places=5)
        self.assertAlmostEqual(m["distortion_factor"], 1.0, places=5)

    def test_nonlinear_load_power_factor_includes_distortion(self):
        harmonics = [
            Harmonic(order=1, rms=0.8, phase_deg=0.0),
            Harmonic(order=3, rms=0.6, phase_deg=0.0),
        ]
        v, i = synthesize_ac(voltage_rms=127.0, current_harmonics=harmonics)
        m = analyze_ac_waveform(v, i, current_harmonics=harmonics)
        self.assertAlmostEqual(m["current_rms_a"], 1.0, places=6)
        self.assertAlmostEqual(m["active_power_w"], 101.6, places=5)
        self.assertAlmostEqual(m["total_power_factor"], 0.8, places=5)
        self.assertAlmostEqual(m["displacement_power_factor"], 1.0, places=5)
        self.assertAlmostEqual(m["distortion_factor"], 0.8, places=5)
        self.assertAlmostEqual(m["current_thd"], 0.75, places=5)

    def test_same_summary_metrics_do_not_identify_harmonic_spectrum(self):
        load_a = [
            Harmonic(order=1, rms=0.8, phase_deg=0.0),
            Harmonic(order=3, rms=0.6, phase_deg=0.0),
        ]
        split = 0.6 / math.sqrt(2.0)
        load_b = [
            Harmonic(order=1, rms=0.8, phase_deg=0.0),
            Harmonic(order=5, rms=split, phase_deg=0.0),
            Harmonic(order=7, rms=split, phase_deg=0.0),
        ]
        va, ia = synthesize_ac(voltage_rms=127.0, current_harmonics=load_a)
        vb, ib = synthesize_ac(voltage_rms=127.0, current_harmonics=load_b)
        ma = analyze_ac_waveform(va, ia, current_harmonics=load_a)
        mb = analyze_ac_waveform(vb, ib, current_harmonics=load_b)

        for field in [
            "voltage_rms_v",
            "current_rms_a",
            "active_power_w",
            "apparent_power_va",
            "total_power_factor",
            "displacement_power_factor",
            "distortion_factor",
            "current_thd",
        ]:
            self.assertAlmostEqual(ma[field], mb[field], places=5)

        self.assertNotEqual(ma["harmonic_orders"], mb["harmonic_orders"])
        self.assertNotAlmostEqual(ma["current_crest_factor"], mb["current_crest_factor"], places=3)

    def test_displayed_p_v_i_do_not_imply_reactive_power_for_nonlinear_load(self):
        harmonics = [
            Harmonic(order=1, rms=0.8, phase_deg=0.0),
            Harmonic(order=3, rms=0.6, phase_deg=0.0),
        ]
        v, i = synthesize_ac(voltage_rms=127.0, current_harmonics=harmonics)
        m = analyze_ac_waveform(v, i, current_harmonics=harmonics)
        self.assertAlmostEqual(m["fundamental_reactive_power_var"], 0.0, places=6)
        self.assertGreater(m["nonactive_power_va"], 0.0)

if __name__ == "__main__":
    unittest.main()
