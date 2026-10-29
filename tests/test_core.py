import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from unit_converter.cli import main
from unit_converter.core import convert, convert_column, dimension_of, parse_quantity


class ConvertTests(unittest.TestCase):
    def test_simple(self):
        self.assertAlmostEqual(convert(5, "mg", "g"), 0.005)
        self.assertAlmostEqual(convert(1, "in", "cm"), 2.54)
        self.assertAlmostEqual(convert(250, "uL", "mL"), 0.25)
        self.assertAlmostEqual(convert(760, "mmHg", "atm"), 1.0, places=4)
        self.assertAlmostEqual(convert(1, "GiB", "MB"), 1073.741824)

    def test_temperature(self):
        self.assertAlmostEqual(convert(37, "°C", "F"), 98.6)
        self.assertAlmostEqual(convert(0, "K", "C"), -273.15)
        with self.assertRaises(ValueError):
            convert(5, "C", "mg")

    def test_molar_conversions(self):
        # NaCl 58.44 g/mol: 58.44 g = 1 mol; 1 mM = 58.44 mg/L
        self.assertAlmostEqual(convert(58.44, "g", "mol", molar_mass=58.44), 1.0)
        self.assertAlmostEqual(convert(2, "mmol", "mg", molar_mass=58.44), 116.88)
        self.assertAlmostEqual(convert(1, "mM", "mg/L", molar_mass=58.44), 58.44)
        self.assertAlmostEqual(convert(5.55, "mg/dL", "mM", molar_mass=180.16), 0.30806, places=4)

    def test_incompatible(self):
        with self.assertRaises(ValueError):
            convert(1, "mg", "mol")
        with self.assertRaises(ValueError):
            dimension_of("furlong")

    def test_parse_quantity(self):
        self.assertEqual(parse_quantity("5.2 mg"), (5.2, "mg"))
        self.assertEqual(parse_quantity("37°C"), (37.0, "°C"))
        self.assertEqual(parse_quantity("1e-3"), (0.001, None))


class ColumnTests(unittest.TestCase):
    def test_convert_column(self):
        rows = [{"w": "500"}, {"w": "1.2 kg"}, {"w": ""}, {"w": "bad"}]
        out, fails = convert_column(rows, "w", "g", "kg", digits=3, new_name="w_kg")
        self.assertEqual([r["w_kg"] for r in out], ["0.5", "1.2", "", ""])
        self.assertEqual(fails, 1)

    def test_cli(self):
        with redirect_stdout(io.StringIO()) as buf:
            main(["100 F", "--to", "C", "-d", "2"])
        self.assertEqual(buf.getvalue().strip(), "37.78 C")
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "a.csv"), os.path.join(d, "b.csv")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write("id,temp\n1,20\n2,30\n")
            main(["--csv", src, "-c", "temp", "--from", "C", "--to", "K", "--suffix", "_K", "-o", out])
            with open(out, encoding="utf-8") as fh:
                self.assertIn("1,20,293.15", fh.read())


if __name__ == "__main__":
    unittest.main()
