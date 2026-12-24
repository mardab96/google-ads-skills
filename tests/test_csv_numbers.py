import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CsvNumberTests(unittest.TestCase):
    def test_numeric_fields(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        for script in ('anomaly_scan.py', 'spike_decompose.py'):
            parse = runpy.run_path(str(scripts / script))['num']
            for raw, expected in [('١٬٢٣٤٫٥', 1234.5), ('۱۲٫۵٪', 12.5),
                                  ('$1,234.50', 1234.5), ('1,234,567', 1234567.0),
                                  ('5%', 5.0), ('0', 0.0), ('', None),
                                  ('1.234,56', None), ('12,50', None)]:
                with self.subTest(script=script, raw=raw):
                    self.assertEqual(parse(raw), expected)

    def test_clicks_with_a_dot_between_thousands_are_missing(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        days = ''.join(f'2026-11-{day:02d},A,100.50,1.234\n' for day in range(1, 31))
        inputs = {
            'anomaly_scan.py': ('Day,Campaign,Cost,Clicks\n' + days, '| clicks | - | - | - |'),
            'spike_decompose.py': (
                'segment,base_cost,base_clicks,base_conv,spike_cost,spike_clicks,spike_conv\n'
                'A,100.50,1.234,10,200.50,1.300,10\n', 'CPC/CVR: click data missing'),
        }
        for script, (text, expected) in inputs.items():
            with self.subTest(script=script), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'export.csv'
                path.write_text(text, encoding='utf-8')
                out = subprocess.run([sys.executable, '-B', scripts / script, path],
                                     capture_output=True, text=True).stdout
                self.assertIn(expected, out)
