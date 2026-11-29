"""Check the UML models of one course module, or of the whole course.

Usage, from the repository root:

    python tools/check.py F2                  Check your exercise in module F2
    python tools/check.py F2 --target solution
    python tools/check.py --changed origin/main
                                              Check every module whose exercise
                                              files changed since a Git ref
    python tools/check.py --course            Check the course itself (CI)

A check has three stages:

1. Parse. Every PlantUML file in the target folder must use the syntax that the
   course teaches. A syntax error is reported with the file and the line.
2. Merge. The diagrams are merged into one model. Two diagrams that contradict
   each other are reported.
3. Check. The module's `checks/checks.py` looks for what the exercise asks for.
   In Part 2, `checks/include.txt` adds the ParcelHub model, and the rules of
   the case study are applied too.

The exit status is 0 if every check passes and 1 otherwise.
"""

from __future__ import annotations

import argparse
import importlib.util
import pathlib
import subprocess
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
REPO_ROOT = TOOLS.parent
PARCELHUB = REPO_ROOT / "part2-software-design" / "parcelhub"
sys.path[:0] = [str(TOOLS), str(PARCELHUB)]
sys.dont_write_bytecode = True

import rules as case_study  # noqa: E402  part2-software-design/parcelhub/rules.py
from umlmodel import Model  # noqa: E402

PART_DIRS = ("part1-fundamentals", "part2-software-design")
TARGETS = ("exercise", "solution", "examples")


class Report:
    """Collects the problems of one check."""

    def __init__(self, target: pathlib.Path) -> None:
        self.target = target
        self.lines: list[str] = []
        self.warnings: list[str] = []

    def fail(self, text: str) -> None:
        if text not in self.lines:
            self.lines.append(text)

    def warn(self, text: str) -> None:
        self.warnings.append(text)

    def expect(self, condition, text: str) -> bool:
        if not condition:
            self.fail(text)
        return bool(condition)


def all_modules() -> list[pathlib.Path]:
    return [p for part in PART_DIRS for p in sorted((REPO_ROOT / part).iterdir()) if (p / "README.md").exists()
            and p.name != "parcelhub"]


def find_module(name: str) -> pathlib.Path:
    for module in all_modules():
        if module.name.split("-")[0].lower() == name.lower():
            return module
    sys.exit(f"There is no module {name}. Use F0 to F9 or S1 to S9.")


def load_python(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(path.stem + "_" + path.parent.parent.name.split("-")[0], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check(module: pathlib.Path, target: str) -> Report:
    folder = module / target
    report = Report(folder)
    files = sorted(folder.glob("*.puml"))
    if not files:
        report.fail(f"{folder.relative_to(REPO_ROOT)} has no .puml file")
        return report
    include = module / "checks" / "include.txt"
    views = include.read_text().split() if include.exists() else []
    model = Model()
    for view in views:
        model.load(*sorted((PARCELHUB / "model").glob(f"PH{view}_*.puml")))
    model.load(*files)
    for error in model.errors:
        report.fail(error)
    if model.errors:
        return report
    for conflict in model.conflicts:
        report.fail(f"conflict: {conflict}")
    case_study.check_types(model, report)
    if views:
        case_study.run(model, report, views)
    checks = module / "checks" / "checks.py"
    if target != "examples" and checks.exists():
        load_python(checks).check(model, report)
    return report


def print_report(name: str, report: Report) -> bool:
    for line in report.lines:
        print(f"  fail     {line}")
    for line in report.warnings:
        print(f"  warning  {line}")
    if report.lines:
        count = len(report.lines)
        print(f"FAIL  {name}: {count} problem{'s' if count > 1 else ''}")
        return False
    print(f"PASS  {name}")
    return True


def check_case_study() -> Report:
    report = Report(PARCELHUB)
    model = Model().load(*sorted((PARCELHUB / "model").glob("*.puml")))
    for line in model.errors + model.conflicts:
        report.fail(line)
    if not model.errors:
        case_study.run(model, report)
    return report


def check_course() -> bool:
    ok = print_report("parcelhub, the case study", check_case_study())
    for module in all_modules():
        for target in TARGETS:
            if not (module / target).is_dir():
                continue
            name = f"{module.name}, {target}"
            report = check(module, target)
            if target == "exercise":
                solved = not report.lines
                broken = any("syntax error" in line for line in report.lines)
                if solved or broken:
                    print_report(name, report)
                    print(f"FAIL  {name}: " + ("the exercise starts out solved" if solved else "it does not parse"))
                    ok = False
                else:
                    print(f"PASS  {name}: fails as it should, with {len(report.lines)} problems")
            else:
                ok = print_report(name, report) and ok
    return ok


def check_changed(base: str) -> bool:
    diff = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=REPO_ROOT,
                          capture_output=True, text=True, check=True).stdout.splitlines()
    changed = [m for m in all_modules()
               if any(f.startswith(f"{m.relative_to(REPO_ROOT).as_posix()}/exercise/") for f in diff)]
    if not changed:
        print(f"No exercise has changed since {base}.")
    return all([print_report(f"{m.name}, exercise", check(m, "exercise")) for m in changed])


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the UML models of the course.")
    parser.add_argument("module", nargs="?", help="a module, such as F2 or S4")
    parser.add_argument("--target", choices=TARGETS, default="exercise")
    parser.add_argument("--changed", metavar="REF", help="check the exercises that changed since a Git ref")
    parser.add_argument("--course", action="store_true", help="check the whole course")
    args = parser.parse_args()
    if args.course:
        return 0 if check_course() else 1
    if args.changed:
        return 0 if check_changed(args.changed) else 1
    if not args.module:
        parser.error("give a module, --changed or --course")
    module = find_module(args.module)
    return 0 if print_report(f"{module.name}, {args.target}", check(module, args.target)) else 1


if __name__ == "__main__":
    sys.exit(main())
