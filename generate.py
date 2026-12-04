"""Write today's practice problem and an empty solution file."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))


def india_date(now: datetime) -> date:
    return now.astimezone(IST).date()


def generate(root: Path, today: date) -> bool:
    """Create the files for `today`. Return False if the day is already logged."""
    log = root / "log" / f"{today.year}" / f"{today.isoformat()}.md"
    if log.exists():
        return False

    problems = json.loads((root / "problems.json").read_text(encoding="utf-8"))
    day = len(list(root.glob("log/*/*.md"))) + 1
    if day > len(problems):
        raise SystemExit(f"All {len(problems)} problems are used. Add more to problems.json.")
    problem = problems[day - 1]

    solution = root / "solutions" / f"{today.isoformat()}.py"
    log.parent.mkdir(parents=True, exist_ok=True)
    solution.parent.mkdir(parents=True, exist_ok=True)

    log.write_text(
        f"# Day {day}: {problem['title']}\n\n"
        f"- Date: {today.isoformat()}\n"
        f"- Difficulty: {problem['difficulty']}\n\n"
        f"{problem['description']}\n\n"
        f"Solution file: [solutions/{solution.name}](../../solutions/{solution.name})\n",
        encoding="utf-8",
    )
    if not solution.exists():
        solution.write_text(
            f'"""Day {day}: {problem["title"]}\n\n{problem["description"]}\n"""\n\n\n'
            "def solve():\n    pass\n",
            encoding="utf-8",
        )
    return True


if __name__ == "__main__":
    today = india_date(datetime.now(timezone.utc))
    created = generate(Path(__file__).parent, today)
    print(f"{today}: {'new problem added' if created else 'already logged'}")
