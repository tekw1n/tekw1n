import unittest
import xml.dom.minidom

from contributions import COLORS, render


class RenderTest(unittest.TestCase):
    def test_one_cell_per_day_with_level_color(self):
        days = [
            {"date": "2026-01-04", "weekday": 0, "contributionCount": 0, "contributionLevel": "NONE"},
            {"date": "2026-01-05", "weekday": 1, "contributionCount": 9, "contributionLevel": "FOURTH_QUARTILE"},
        ]
        svg = render({"totalContributions": 9, "weeks": [{"contributionDays": days}]})
        cells = xml.dom.minidom.parseString(svg).getElementsByTagName("rect")[1:]
        self.assertEqual([c.getAttribute("fill") for c in cells], [COLORS["NONE"], COLORS["FOURTH_QUARTILE"]])
        self.assertIn("9 contributions", svg)


if __name__ == "__main__":
    unittest.main()
