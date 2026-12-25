import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.generate_contribution_city import load, svg
from scripts.generate_contribution_tree import contribution_data, make_svg


def payload(counts):
    weeks = []
    for week_index, values in enumerate(counts):
        weeks.append({
            "contributionDays": [
                {"date": f"2026-01-{week_index * 7 + day + 1:02d}", "contributionCount": value}
                for day, value in enumerate(values)
            ]
        })
    return {
        "data": {
            "user": {
                "contributionsCollection": {
                    "contributionCalendar": {"weeks": weeks}
                }
            }
        }
    }


class ContributionGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.data = payload([[0, 1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12, 13]])

    def test_city_loader_reads_calendar_days(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "contributions.json"
            source.write_text(json.dumps(self.data), encoding="utf-8")
            days = load(source)
        self.assertEqual(len(days), 14)
        self.assertEqual(days[0][1], 0)
        self.assertEqual(days[-1][1], 13)

    def test_city_svg_has_accessible_title_and_description(self):
        days = [(f"2026-01-{i + 1:02d}", i) for i in range(14)]
        output = svg(days)
        self.assertIn('aria-labelledby="t d"', output)
        self.assertIn("CONTRIBUTION CITY", output)
        self.assertIn("Chenthurr Contribution City", output)
        self.assertTrue(output.endswith("</svg>"))

    def test_tree_loader_reads_calendar_days(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "contributions.json"
            source.write_text(json.dumps(self.data), encoding="utf-8")
            days = contribution_data(str(source))
        self.assertEqual(len(days), 14)
        self.assertEqual(days[-1], ("2026-01-14", 13))

    def test_tree_svg_handles_empty_calendar(self):
        output = make_svg([])
        self.assertIn('aria-labelledby="title desc"', output)
        self.assertIn("Chenthurr GitHub Contribution City", output)
        self.assertTrue(output.endswith("</svg>"))

    def test_tree_svg_rejects_no_data_only_at_input_boundary(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.json"
            source.write_text("{}", encoding="utf-8")
            with self.assertRaises(KeyError):
                contribution_data(str(source))


if __name__ == "__main__":
    unittest.main()
