"""Check every claim of the ParcelHub design against its requirement.

Usage, from the repository root:

    python part2-software-design/parcelhub/scripts/verify_design.py [--report FILE] FILE...

Each claim is a <<satisfy>> dependency. If the requirement has a constraint, the
script evaluates the constraint on the claiming element. Otherwise the
requirement needs a test case.

The script also prints what is known about each test case. A test case that has
not run is reported, and does not fail the check. Last, it prints what the rules
for the profile, the requirements and the verification view report.

The exit status is 0 if no claim, no test run and no rule fails, and 1 otherwise.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[3] / "tools"), str(HERE.parents[1])]

from evaluate import CannotEvaluate, names_in, show, value  # noqa: E402
from rules import (  # noqa: E402
    check_profile, check_requirements, check_verification, claim_problem, claim_result, claims, test_cases, test_runs,
)
from umlmodel import Model  # noqa: E402


def rows(m: Model) -> list[tuple[str, str, str, str]]:
    """The result, the requirement, the element and the detail of every claim."""
    found = []
    for element, requirement in sorted(claims(m), key=lambda c: m.tag(c[1], "id") or ""):
        name = m.tag(requirement, "id") or requirement
        constraint = m.tag(requirement, "constraint")
        tests = test_cases(m, requirement)
        problem = claim_problem(m, element, requirement)
        if problem:
            found.append(("FAILS", name, element, problem))
            continue
        try:
            result = claim_result(m, element, requirement)
        except CannotEvaluate as problem:
            found.append(("FAILS", name, element, str(problem)))
            continue
        if result is None:
            text = f"no constraint, test {', '.join(m.tag(t, 'id') or t for t in tests)}" if tests else \
                "no constraint and no test case"
            found.append(("test" if tests else "FAILS", name, element, text))
        else:
            values = ", ".join(f"{n} = {show(value(m, element, n))}" for n in sorted(names_in(constraint)))
            found.append(("holds" if result else "FAILS", name, element, f"{values}. Constraint: {constraint}"))
    return found


def test_rows(m: Model) -> list[tuple[str, str, str, str]]:
    """What is known about each test case. A specified test proves nothing until it has run."""
    found = []
    for t in sorted(m.with_stereotype("testCase"), key=lambda e: e.tags.get("id", "")):
        runs = sorted((m.get(x) for x in test_runs(m, t.name)), key=lambda e: e.tags.get("id", ""))
        verifies = ", ".join(m.tag(x.dst, "id") or x.dst for x in m.rels(src=t.name, stereotype="verify"))
        if not runs:
            found.append(("not run", t.tags.get("id", t.name), verifies, ""))
        for run in runs:
            detail = f"release {run.tags.get('release', '?')}"
            detail += f", {run.tags['system']}" if "system" in run.tags else ""
            detail += f", measured {run.tags['measured']}" if "measured" in run.tags else ""
            found.append((run.tags.get("verdict", "error"), t.tags.get("id", t.name), verifies, detail))
    return found


class Problems(list):
    """Collects what the shared rules report."""

    def fail(self, text: str) -> None:
        if text not in self:
            self.append(text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check every claim of the ParcelHub design.")
    parser.add_argument("--report", type=pathlib.Path, help="write a Markdown report to this file")
    parser.add_argument("files", nargs="+", type=pathlib.Path)
    args = parser.parse_args()
    m = Model().load(*args.files)
    for problem in m.errors + m.conflicts:
        print(problem, file=sys.stderr)
    if m.errors or m.conflicts:
        return 1
    found = rows(m)
    for result, name, element, detail in found:
        print(f"{result:<6} {name:<7} {element}: {detail}")
    tests = test_rows(m)
    for verdict, name, verifies, detail in tests:
        print(f"{verdict:<8} {name}   verifies {verifies}" + (f": {detail}" if detail else ""))
    problems = Problems()
    for rules in (check_profile, check_requirements, check_verification):
        rules(m, problems)
    for problem in problems:
        print(f"rule     {problem}")
    failed = sum(r[0] == "FAILS" for r in found)
    failed_tests = sum(r[0] in ("fail", "error") for r in tests)
    print(f"{len(found)} claims, {failed} failed. {len(tests)} tests, {failed_tests} failed, "
          f"{sum(r[0] == 'not run' for r in tests)} not run")
    if args.report:
        lines = ["# ParcelHub verification report", "", "| Result | Requirement | Element | Detail |", "|---|---|---|---|"]
        lines += [f"| {' | '.join(r)} |" for r in found]
        lines += ["", "| Verdict | Test case | Verifies | Detail |", "|---|---|---|---|"]
        lines += [f"| {' | '.join(r)} |" for r in tests]
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 1 if failed or failed_tests or problems else 0


if __name__ == "__main__":
    sys.exit(main())
