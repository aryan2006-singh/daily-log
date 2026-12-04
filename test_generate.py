import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

import generate

PROBLEMS = [
    {"title": "First", "difficulty": "easy", "description": "Do the first thing."},
    {"title": "Second", "difficulty": "medium", "description": "Do the second thing."},
]


class GenerateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "problems.json").write_text(json.dumps(PROBLEMS), encoding="utf-8")

    def read(self, relative):
        return (self.root / relative).read_text(encoding="utf-8")

    def test_writes_log_and_solution_for_the_day(self):
        self.assertTrue(generate.generate(self.root, date(2026, 12, 4)))
        self.assertIn("First", self.read("log/2026/2026-12-04.md"))
        self.assertIn("Do the first thing.", self.read("log/2026/2026-12-04.md"))
        self.assertIn("def solve", self.read("solutions/2026-12-04.py"))
        compile(self.read("solutions/2026-12-04.py"), "solution", "exec")

    def test_next_day_gets_next_problem_across_years(self):
        generate.generate(self.root, date(2026, 12, 31))
        generate.generate(self.root, date(2027, 1, 1))
        self.assertIn("Second", self.read("log/2027/2027-01-01.md"))

    def test_second_run_on_same_day_changes_nothing(self):
        generate.generate(self.root, date(2026, 12, 4))
        (self.root / "solutions/2026-12-04.py").write_text("mine", encoding="utf-8")
        self.assertFalse(generate.generate(self.root, date(2026, 12, 4)))
        self.assertEqual("mine", self.read("solutions/2026-12-04.py"))

    def test_existing_solution_is_never_overwritten(self):
        (self.root / "solutions").mkdir()
        (self.root / "solutions/2026-12-04.py").write_text("mine", encoding="utf-8")
        generate.generate(self.root, date(2026, 12, 4))
        self.assertEqual("mine", self.read("solutions/2026-12-04.py"))

    def test_fails_clearly_when_problems_run_out(self):
        generate.generate(self.root, date(2026, 12, 4))
        generate.generate(self.root, date(2026, 12, 5))
        with self.assertRaisesRegex(SystemExit, "Add more to problems.json"):
            generate.generate(self.root, date(2026, 12, 6))
        self.assertFalse((self.root / "log/2026/2026-12-06.md").exists())

    def test_today_is_the_date_in_india(self):
        late_utc = datetime(2026, 12, 4, 20, 0, tzinfo=timezone.utc)
        self.assertEqual(date(2026, 12, 5), generate.india_date(late_utc))


class ProblemListTest(unittest.TestCase):
    def test_shipped_list_is_complete_and_unique(self):
        path = Path(__file__).with_name("problems.json")
        problems = json.loads(path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(problems), 60)
        self.assertEqual(len(problems), len({p["title"] for p in problems}))
        for p in problems:
            self.assertTrue(p["title"] and p["description"])
            self.assertIn(p["difficulty"], {"easy", "medium", "hard"})
            self.assertNotIn('"""', p["title"] + p["description"])


if __name__ == "__main__":
    unittest.main()
