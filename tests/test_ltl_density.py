import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

import ltl_density as engine  # noqa: E402


class TestLtlNmfcDensityEngine(unittest.TestCase):
    def test_18_class_and_docket_2025_scale_counts(self):
        self.assertEqual(len(engine.NMFC_18_BRACKETS), 18)
        self.assertEqual(engine.NMFC_18_BRACKETS[0]["cls18"], 50)
        self.assertEqual(engine.NMFC_18_BRACKETS[-1]["cls18"], 500)
        self.assertEqual(len(engine.DOCKET_2025_13_SCALE), 13)
        self.assertEqual(engine.DOCKET_2025_13_SCALE[0]["cls"], 50)
        self.assertEqual(engine.DOCKET_2025_13_SCALE[-1]["cls"], 400)

    def test_lookup_class_18_all_thresholds(self):
        cases = [
            (55, 50), (50, 50), (49.99, 55), (35, 55), (30, 60), (22.5, 65),
            (15, 70), (13.5, 77.5), (12, 85), (10.5, 92.5), (9, 100), (8, 110),
            (7, 125), (6, 150), (5, 175), (4, 200), (3, 250), (2, 300),
            (1, 400), (0.99, 500), (0, 500),
        ]
        for pcf, expected in cases:
            self.assertEqual(engine.lookup_class_18(pcf)["bracket"]["cls18"], expected, f"PCF {pcf}")

    def test_lookup_class_2025_all_thresholds(self):
        cases = [
            (50, 50), (35, 55), (30, 60), (22.5, 65), (15, 70),
            (14.99, 85), (13.5, 85), (12, 85),
            (11.99, 92.5), (10.0, 92.5),
            (9.99, 100), (8.0, 100),
            (7.99, 125), (6.0, 125),
            (5.99, 175), (4.0, 175),
            (3.99, 250), (2.0, 250),
            (1.99, 300), (1.0, 300),
            (0.99, 400), (0, 400),
        ]
        for pcf, expected in cases:
            self.assertEqual(engine.lookup_class_2025(pcf)["tier"]["cls"], expected, f"PCF {pcf}")

    def test_compare_density_scales_shift_flags(self):
        up = engine.compare_density_scales(14.0)
        self.assertEqual(up["standardClass18"], 77.5)
        self.assertEqual(up["docket2025Class13"], 85)
        self.assertEqual(up["docketShiftDelta"], 7.5)
        self.assertTrue(up["docketShiftFlagged"])
        self.assertEqual(up["docketShiftDirection"], "increase")

        split_down = engine.compare_density_scales(10.2)
        self.assertEqual(split_down["standardClass18"], 100)
        self.assertEqual(split_down["docket2025Class13"], 92.5)
        self.assertEqual(split_down["docketShiftDelta"], -7.5)
        self.assertEqual(split_down["docketShiftDirection"], "decrease")

        aligned = engine.compare_density_scales(9.5)
        self.assertEqual(aligned["docketShiftDelta"], 0)
        self.assertFalse(aligned["docketShiftFlagged"])
        self.assertEqual(aligned["docketShiftDirection"], "aligned")

        low_down = engine.compare_density_scales(0.75)
        self.assertEqual(low_down["standardClass18"], 500)
        self.assertEqual(low_down["docket2025Class13"], 400)
        self.assertEqual(low_down["docketShiftDelta"], -100)

    def test_industrial_mixed_preset(self):
        m = engine.calculate_ltl_density(engine.PRESETS["industrial_mixed"])
        self.assertEqual(m["totalUnitCount"], 3)
        self.assertEqual(m["totalWeightLbs"], 2520)
        self.assertEqual(m["totalActualCubeFt"], 200.89)
        self.assertEqual(m["effectiveDensityPcf"], 12.54)
        self.assertEqual(m["standardClass18"], 85)
        self.assertEqual(m["docket2025Class13"], 85)
        self.assertFalse(m["docketShiftFlagged"])
        self.assertEqual(m["estimatedLinearFeet"], 7.33)
        self.assertFalse(m["lfrTriggered"])
        self.assertTrue(m["bulgeTriggersReclass18"])
        self.assertEqual(m["bulgeClass18"], 92.5)

    def test_pallet_tare_modes(self):
        base_units = [
            {"label": "Skid", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 40, "weightLbs": 500, "stackable": True},
            {"label": "Loose Cartons", "type": "carton", "qty": 4, "lengthIn": 24, "widthIn": 20, "heightIn": 20, "weightLbs": 40, "stackable": True},
        ]
        inc = engine.calculate_ltl_density({"tareMode": "included", "tarePerUnitLbs": 45, "units": base_units})
        pal = engine.calculate_ltl_density({"tareMode": "pallets_only", "tarePerUnitLbs": 45, "units": base_units})
        all_u = engine.calculate_ltl_density({"tareMode": "all_units", "tarePerUnitLbs": 45, "units": base_units})

        self.assertEqual(inc["totalAddedTareLbs"], 0)
        self.assertEqual(inc["totalWeightLbs"], 1160)
        self.assertEqual(pal["totalAddedTareLbs"], 90)
        self.assertEqual(pal["totalWeightLbs"], 1250)
        self.assertEqual(all_u["totalAddedTareLbs"], 270)
        self.assertEqual(all_u["totalWeightLbs"], 1430)

    def test_non_stackable_vertical_96_rule(self):
        payload = {
            "nonStackableCubeRule": "actual",
            "units": [
                {"label": "Short Fragile Skid", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 40, "weightLbs": 800, "stackable": False},
            ],
        }
        actual = engine.calculate_ltl_density(payload)
        vertical = engine.calculate_ltl_density({**payload, "nonStackableCubeRule": "vertical_96"})

        self.assertEqual(actual["effectiveDensityPcf"], 18)
        self.assertEqual(actual["standardClass18"], 70)
        self.assertEqual(vertical["effectiveDensityPcf"], 7.5)
        self.assertEqual(vertical["standardClass18"], 125)
        self.assertEqual(vertical["docket2025Class13"], 125)
        self.assertEqual(actual["vertical96Pcf"], vertical["effectiveDensityPcf"])

    def test_linear_foot_rule_and_cubic_capacity_rule(self):
        near = engine.calculate_ltl_density(engine.PRESETS["bulky_ecommerce"])
        self.assertEqual(near["estimatedLinearFeet"], 10.67)
        self.assertFalse(near["lfrTriggered"])
        self.assertTrue(any(f["tag"] == "NEAR LFR LIMIT" for f in near["auditFindings"]))

        lfr = engine.calculate_ltl_density({
            "units": [
                {"label": "48x48 Non-Stackable Display Pallets", "type": "pallet", "qty": 6, "lengthIn": 48, "widthIn": 48, "heightIn": 74, "weightLbs": 310, "stackable": False},
            ]
        })
        self.assertEqual(lfr["estimatedLinearFeet"], 12)
        self.assertTrue(lfr["lfrTriggered"])
        self.assertTrue(any(f["tag"] == "LINEAR FOOT RULE" for f in lfr["auditFindings"]))

        m2 = engine.calculate_ltl_density({
            "units": [
                {"label": "Wide Light Skids", "type": "pallet", "qty": 12, "lengthIn": 48, "widthIn": 48, "heightIn": 48, "weightLbs": 250, "stackable": True},
            ]
        })
        self.assertEqual(m2["totalActualCubeFt"], 768)
        self.assertLess(m2["actualDensityPcf"], 6)
        self.assertTrue(m2["lfrTriggered"])

    def test_over_length_and_extreme_length_detection(self):
        m = engine.calculate_ltl_density(engine.PRESETS["oversize_crate"])
        self.assertEqual(m["overLengthUnits"], 1)
        self.assertEqual(m["extremeLengthUnits"], 0)
        self.assertTrue(any(f["tag"] == "OVER-LENGTH >=8 FT" for f in m["auditFindings"]))

        extreme = engine.calculate_ltl_density({
            "units": [
                {"label": "14-Foot Steel Beam Bundle", "type": "bundle", "qty": 1, "lengthIn": 168, "widthIn": 24, "heightIn": 18, "weightLbs": 1800, "stackable": False},
            ]
        })
        self.assertEqual(extreme["extremeLengthUnits"], 1)
        self.assertTrue(any(f["tag"] == "EXTREME LENGTH >=12 FT" for f in extreme["auditFindings"]))

    def test_docket_2025_shift_boundary_and_bulge(self):
        m = engine.calculate_ltl_density(engine.PRESETS["docket_2025_shift_boundary"])
        self.assertEqual(m["effectiveDensityPcf"], 14)
        self.assertEqual(m["standardClass18"], 77.5)
        self.assertEqual(m["docket2025Class13"], 85)
        self.assertEqual(m["docketShiftDelta"], 7.5)
        self.assertTrue(m["docketShiftFlagged"])
        self.assertEqual(m["bulgeDensityPcf"], 12.34)
        self.assertEqual(m["bulgeClass18"], 85)
        self.assertTrue(m["bulgeTriggersReclass18"])

    def test_linear_feet_helper_cases(self):
        stacked = engine.compute_linear_feet_for_row(48, 40, 48, 4, True)
        self.assertEqual(stacked["floorSpots"], 2)
        self.assertAlmostEqual(stacked["linearFeet"], 3.33, places=2)

        tall = engine.compute_linear_feet_for_row(48, 40, 60, 4, True)
        self.assertEqual(tall["floorSpots"], 4)
        self.assertAlmostEqual(tall["linearFeet"], 6.67, places=2)

        wide = engine.compute_linear_feet_for_row(100, 98, 40, 1, False)
        self.assertEqual(wide["floorSpots"], 1)
        self.assertAlmostEqual(wide["linearFeet"], 8.33, places=2)

    def test_input_validation_errors(self):
        with self.assertRaises(ValueError):
            engine.calculate_ltl_density({"units": []})
        with self.assertRaises(ValueError):
            engine.calculate_ltl_density({"tareMode": "bogus", "units": [{"lengthIn": 48, "widthIn": 40, "heightIn": 48, "weightLbs": 500}]})
        with self.assertRaises(ValueError):
            engine.calculate_ltl_density({"nonStackableCubeRule": "bogus", "units": [{"lengthIn": 48, "widthIn": 40, "heightIn": 48, "weightLbs": 500}]})
        with self.assertRaises(ValueError):
            engine.calculate_ltl_density({"units": [{"lengthIn": 0, "widthIn": 40, "heightIn": 48, "weightLbs": 500}]})

    def test_format_spec_sheet(self):
        m = engine.calculate_ltl_density(engine.PRESETS["industrial_mixed"])
        spec = engine.format_spec_sheet(m)
        self.assertIn("STRONG TOWER CONSULTING, LLC", spec)
        self.assertIn("Class 85", spec)
        self.assertNotIn("\u2014", spec)

    def test_python_cli_subcommands(self):
        py_cli = str(ROOT / "python" / "ltl_density.py")
        sample = str(ROOT / "samples" / "docket_2025_shift_boundary.json")
        out = json.loads(subprocess.check_output([sys.executable, py_cli, "calc", "--file", sample], text=True))
        self.assertEqual(out["standardClass18"], 77.5)
        self.assertEqual(out["docket2025Class13"], 85)

        lookup = json.loads(subprocess.check_output([sys.executable, py_cli, "lookup", "--pcf", "14"], text=True))
        self.assertEqual(lookup["docketShiftDelta"], 7.5)

        quick = json.loads(
            subprocess.check_output(
                [sys.executable, py_cli, "quick", "--length", "48", "--width", "40", "--height", "40", "--weight", "800", "--qty", "2", "--non-stackable", "--nonstack-rule", "vertical_96"],
                text=True,
            )
        )
        self.assertEqual(quick["effectiveDensityPcf"], 7.5)
        self.assertEqual(quick["standardClass18"], 125)

        tbl = json.loads(subprocess.check_output([sys.executable, py_cli, "table"], text=True))
        self.assertEqual(len(tbl), 18)

    def test_100_percent_node_python_cross_runtime_parity(self):
        node_cli = str(ROOT / "bin" / "cli.mjs")
        py_cli = str(ROOT / "python" / "ltl_density.py")
        sample_files = sorted((ROOT / "samples").glob("*.json"))
        self.assertEqual(len(sample_files), 5)

        for sf in sample_files:
            node_out = json.loads(subprocess.check_output(["node", node_cli, "calc", "--file", str(sf)], text=True))
            py_out = json.loads(subprocess.check_output([sys.executable, py_cli, "calc", "--file", str(sf)], text=True))
            self.assertEqual(node_out, py_out, f"Cross-runtime JSON mismatch for {sf.name}")

            node_spec = subprocess.check_output(["node", node_cli, "calc", "--file", str(sf), "--format", "spec"], text=True).replace("\r\n", "\n").strip()
            py_spec = subprocess.check_output([sys.executable, py_cli, "calc", "--file", str(sf), "--format", "spec"], text=True).replace("\r\n", "\n").strip()
            self.assertEqual(node_spec, py_spec, f"Cross-runtime spec mismatch for {sf.name}")

        # Sweep vertical_96 + tare combinations across both runtimes
        sweep_cases = [
            ["quick", "--length", "48", "--width", "40", "--height", "44", "--weight", "610", "--qty", "3", "--non-stackable", "--nonstack-rule", "vertical_96", "--tare-mode", "pallets_only", "--tare-lbs", "45"],
            ["quick", "--length", "96", "--width", "48", "--height", "50", "--weight", "950", "--qty", "2", "--tare-mode", "all_units", "--tare-lbs", "50"],
            ["lookup", "--pcf", "10.2"],
            ["lookup", "--pcf", "14.0"],
            ["lookup", "--pcf", "0.5"],
        ]
        for args in sweep_cases:
            node_out = json.loads(subprocess.check_output(["node", node_cli, *args], text=True))
            py_out = json.loads(subprocess.check_output([sys.executable, py_cli, *args], text=True))
            self.assertEqual(node_out, py_out, f"Cross-runtime mismatch on args {args}")


if __name__ == "__main__":
    unittest.main()
