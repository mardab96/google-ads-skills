import runpy
import unittest
from pathlib import Path


class CsvNumberTests(unittest.TestCase):
    def test_numeric_fields(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        for script in ('anomaly_scan.py', 'spike_decompose.py'):
            parse = runpy.run_path(str(scripts / script))['num']
            for raw, expected in [('١٬٢٣٤٫٥', 1234.5), ('۱۲٫۵٪', 12.5),
                                  ('$1,234.50', 1234.5), ('5%', 5.0), ('', 0.0)]:
                with self.subTest(script=script, raw=raw):
                    self.assertEqual(parse(raw), expected)
