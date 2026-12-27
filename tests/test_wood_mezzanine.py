import unittest

from projects.wood_mezzanine.mezzanine_joist import (
    analyze_joist,
    rectangular_section_properties,
)


class TestMezzanineJoist(unittest.TestCase):
    def test_udl_and_center_point_load(self):
        result = analyze_joist(
            span_m=4.0,
            floor_load_kn_per_m2=2.0,
            joist_spacing_m=0.5,
            young_modulus_pa=200e9,
            second_moment_m4=1e-5,
            point_load_n=1_000,
            section_modulus_m3=2e-4,
        )
        self.assertAlmostEqual(result.line_load_n_per_m, 1_000)
        self.assertAlmostEqual(result.left_reaction_n, 4_500)
        self.assertAlmostEqual(result.right_reaction_n, 4_500)
        self.assertAlmostEqual(result.max_moment_nm, 5_000)
        self.assertAlmostEqual(result.max_bending_stress_pa, 25e6)
        self.assertGreater(result.midspan_deflection_m, 0)

    def test_no_point_load(self):
        result = analyze_joist(4, 2, 0.5, 200e9, 1e-5)
        self.assertAlmostEqual(result.left_reaction_n, 2_000)
        self.assertAlmostEqual(result.max_moment_nm, 2_000)

    def test_rectangular_section_properties_70_by_200_mm(self):
        inertia, modulus = rectangular_section_properties(0.070, 0.200)
        self.assertAlmostEqual(inertia, 4.6666666667e-5)
        self.assertAlmostEqual(modulus, 4.6666666667e-4)

    def test_reference_c24_geometry_and_load(self):
        inertia, modulus = rectangular_section_properties(0.070, 0.200)
        result = analyze_joist(
            span_m=3.05,
            floor_load_kn_per_m2=300 * 9.81 / 1_000,
            joist_spacing_m=0.300,
            young_modulus_pa=11e9,
            second_moment_m4=inertia,
            section_modulus_m3=modulus,
        )
        self.assertAlmostEqual(result.line_load_n_per_m, 882.9, places=6)
        self.assertAlmostEqual(result.left_reaction_n, 1346.4225, places=4)
        self.assertAlmostEqual(result.max_moment_nm, 1026.64715625, places=5)
        self.assertAlmostEqual(result.midspan_deflection_m * 1e3, 1.937984, places=5)
        self.assertAlmostEqual(result.max_bending_stress_pa / 1e6, 2.199958, places=5)

    def test_invalid_spacing(self):
        with self.assertRaises(ValueError):
            analyze_joist(4, 2, 0, 200e9, 1e-5)

    def test_invalid_section_modulus(self):
        with self.assertRaises(ValueError):
            analyze_joist(4, 2, 0.5, 200e9, 1e-5, section_modulus_m3=0)

    def test_invalid_rectangle(self):
        with self.assertRaises(ValueError):
            rectangular_section_properties(0.07, 0)


if __name__ == "__main__":
    unittest.main()
