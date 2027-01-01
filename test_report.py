"""Checks for the public reporting layer, independent of any trading application."""
import math
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import report


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = report.ROOT / "data/checkpoints.csv"
        cls.rows = report.load(cls.path)

    def test_window_and_blocks(self):
        monthly = report.months(self.rows)
        self.assertEqual([r.through.strftime("%Y-%m") for r in monthly],
                         [f"2026-{m:02}" for m in range(7, 13)])
        self.assertEqual([r.sessions for r in monthly], [22, 21, 21, 22, 20, 22])
        self.assertEqual(len(self.rows), 24)
        self.assertEqual(self.rows[-1].through.isoformat(), "2026-12-31")

    def test_compounded_returns_match_terminal_index(self):
        monthly = report.months(self.rows)
        starts = [report.BASE] + [m.index for m in monthly[:-1]]
        changes = [report.change(m.index, start) for m, start in zip(monthly, starts)]
        for i, series in enumerate(zip(*changes)):
            self.assertAlmostEqual(math.prod(1 + r for r in series), monthly[-1].index[i] / 100)

    def test_daily_trough_is_not_replaced_with_month_end(self):
        july = report.months(self.rows)[0]
        self.assertAlmostEqual(july.worst[1], -0.305019, places=5)
        self.assertLess(july.worst[1], report.change(july.index)[1])
        self.assertEqual(report.minimum(self.rows), report.minimum(report.months(self.rows)))

    def test_invalid_input_rejected(self):
        header, a, b, *_ = self.path.read_text().splitlines()
        for records in ([], [a, a], [b, a], [a.replace(",6,", ",0,", 1)],
                        ["2026-07-09,6,nan,100,101,0,0,0"],
                        ["2026-07-09,6,75,100,101,-0.01,0,0"]):
            with self.subTest(records=records), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "example.csv"
                path.write_text("\n".join([header, *records]))
                with self.assertRaises(ValueError):
                    report.load(path)

    def test_published_chart_and_table(self):
        self.assertIn(report.table(self.rows), (report.ROOT / "README.md").read_text(encoding="utf-8"))
        figure = report.chart(self.rows)
        ET.fromstring(figure)
        self.assertEqual(figure, (report.ROOT / "assets/performance.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
