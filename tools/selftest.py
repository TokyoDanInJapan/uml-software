"""Test the course tools against the course's own models.

Each test plants one mistake in a copy of a model, and checks that the tools
report it. Run it from the repository root: python tools/selftest.py
"""

from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import check  # noqa: E402
from umlmodel import Model  # noqa: E402

MODEL = check.PARCELHUB / "model"
VERIFY = check.PARCELHUB / "scripts" / "verify_design.py"

# Each row plants one mistake: the file, the old text, the new text, and part of the report.
MISTAKES = [
    ("PH00", "firmware --|> softwareComponent\n", "", "firmware: A stereotype extends a metaclass"),
    ("PH01", "Courier -- ReturnExpiredParcel\n", "", "ReturnExpiredParcel: A use case has an actor"),
    ("PH01", "CourierCodeEntered\nhub", "Knock\nhub", "provides no interface with Knock"),
    ("PH02", "SR_03 ..> SN_02 : <<deriveReqt>>\n", "", "SN_02: No system requirement is derived"),
    ("PH02", 'id = "SR-04"', 'id = "SR-40"', "the id SR-40 and the name do not match"),
    ("PH02", "doorOpenLatency <= 2", "doorLatency <= 2", "ParcelHubSystem has no attribute doorLatency"),
    ("PH02", "The system shall unlock", "The system will unlock", "says what the subject shall do"),
    ("PH03", '  technology = "Go"\n  owningTeam = "Security"', '  technology = "Go"', "the tag owningTeam has no value"),
    ("PH03", "<<component>> <<gateway>> {", "<<component>> <<gatway>> {", "<<gatway>> is not a stereotype"),
    ("PH03", "DoorDriver -- DoorControl\n", "", "DoorControl: Something requires this interface, but nothing"),
    ("PH03", "touchPort --> TouchScreenUi : <<delegate>>\n", "", "touchPort: The port delegates to no part"),
    ("PH03", 'LockerFirmware *-- "codeCache 1" CodeCache', 'LockerFirmware *-- "cache 1" CodeCache', "has no part codeCache"),
    ("PH03", "doorDriver.actuationTime", "doorDriver.unlockLatency", "has no attribute unlockLatency"),
    ("PH04", "interface CodeCheck <<inProcess>> {", "interface CodeCheck {", "CodeCheck: An interface states its protocol"),
    ("PH04", "request : BookingRequest", "request : BookingOrder", "the type BookingOrder is not defined"),
    ("PH05", "Booting --> Running : SelfTestPassed\n", "Booting --> [*] : SelfTestPassed\n", "nothing reaches the state Running"),
    ("PH05", "Occupied --> AwaitingReturn : CodeExpired", "Occupied --> AwaitingReturn : CodeExpird", "CodeExpird is not a signal"),
    ("PH05", "AwaitingReturn --> Available : ReturnCompleted\n", "", "AwaitingReturn is a dead end"),
    ("PH05", "ui -> accessControl : checkCode", "ui ->> accessControl : checkCode", "the arrow of checkCode must be ->"),
    ("PH05", "fleet ->> bookings : ParcelDeposited", "notifications ->> bookings : ParcelDeposited", "does not require FleetEvents"),
    ("PH05", "|CodeCache|\n:Look up", "|BookingService|\n:Look up", "runs on BookingService, outside LockerFirmware"),
    ("PH06", 'node "modem : LteModem" as modem\n', 'node "modem : CampusServer" as modem\n', "picks 0 options for NetworkConnection"),
    ("PH06", "memoryBudgetMiB = 256", "memoryBudgetMiB = 200", "needs 240 MiB, against a budget of 200 MiB"),
    ("PH06", "ParcelSchema ..> ParcelDatabase : <<manifest>>\n", "", "ParcelSchema: An artifact manifests"),
    ("PH07", "CodeCache ..> SWR_01 : <<satisfy>>", "AccessCodeService ..> SWR_01 : <<satisfy>>", "SWR_01 applies to CodeCache"),
    ("PH07", "TC_01 ..> SR_01 : <<verify>>\n", "", "SR_01: This requirement has no constraint and no test case"),
    ("PH07", "unlockLatency <= 1.5", "unlockLatency <= 1", "the design does not satisfy SWR_02"),
]

# Mistakes that the peer review found, which the first version of the rules let through.
MISTAKES += [
    ("PH03", "processingTime : Seconds = 0.15", "processingTime : Hours = 0.15", "adds or subtracts Hours and Seconds"),
    ("PH03", "memoryFootprint : MiB = 120", "memoryFootprint : MiB = -120", "not negative"),
    ("PH03", "  processingTime : Seconds = 0.15\n  memoryFootprint : MiB = 120\n", "  processingTime : Seconds = 0.15\n",
     "TouchScreenUi has no attribute memoryFootprint"),
    ("PH03", "actuationTime : Seconds = 0.8", "actuationTime : Seconds = 1 / 0", "division by zero"),
    ("PH03", "touchPort --> TouchScreenUi", "touchPort --> LockerFirmware", "touchPort"),
    ("PH05", "after(codeValidity)", "after(codeLife)", "BookingService has no duration for after(codeLife)"),
    ("PH05", "|CodeCache|\n:Look", "|MessagingGateway|\n:Look", "runs on MessagingGateway, outside LockerFirmware"),
    ("PH05", "Available --> OutOfService : FaultDetected", "Available --> OutOfService : ReserveCompartment [x]", "can fire together"),
    ("PH06", "ramMiB = 512", "ramMiB = 256", "more than half of the 256 MiB"),
    ("PH06", "memoryBudgetMiB = 256", "memoryBudgetMiB = lots", "does not fit the type Integer"),
    ("PH06", "@startuml PH06_CampusNetwork", "@startuml X1\nmainframe deployment CityNetwork\n"
     'node "database : ManagedDatabase" as database {\nartifact "x" as LockerFirmwareImage\n}\n@enduml\n'
     "@startuml PH06_CampusNetwork", "LockerFirmwareImage is on board and on database"),
    ("PH07", 'constraint = "storesHashesOnly"', 'constraint = "42"', "is not true or false"),
    ("PH07", "TC_01 ..> SR_01 : <<verify>>", "ParcelHubX ..> SR_01 : <<verify>>\nclass ParcelHubX", "<<verify>> leads from a test case"),
    ("PH07", "verdict = pass", "verdict = fail", "TR_01: The verdict is fail"),
    ("PH03", "  processingTime : Seconds = 0.15", "  workers : Integer = 1.5\n  processingTime : Seconds = 0.15", "declared as Integer"),
    ("PH03", "parts.memoryFootprint->sum()", "sum_parts()", "cannot read the expression"),
    ("PH03", "parts.memoryFootprint->sum()", "240 - 120", "is not the sum of its parts"),
    ("PH03", '"ui 1" TouchScreenUi', '"ui 2" TouchScreenUi', "needs 360 MiB"),
    ("PH03", '"ui 1" TouchScreenUi', '"ui 1..*" TouchScreenUi', "no fixed number of TouchScreenUi"),
    ("PH05", "after(codeValidity)", "after(720 h)", "no state machine of BookingService uses this duration"),
    ("PH07", "measured = 1.12", "measured = 20", "20 misses the limit of SWR_02"),
    ("PH07", 'constraint = "storesHashesOnly"', 'constraint = "-storesHashesOnly = -storesHashesOnly"', "arithmetic on a Boolean"),
    ("PH07", "verdict = pass", "verdict = fine", "the value fine of the tag verdict"),
]

# Each row changes a solution: the module, the old text, the new text, and whether it must pass.
ANSWERS = [
    ("F1", "  + reserve(sku : String, quantity : Integer) : Boolean", "  + reserve(sku : String, quantity : Integer) : String", False),
    ("F2", "  placed\n  paid\n", "  paid\n  placed\n", True),
    ("F2", "+ total() : Money", "{static}", False),
    ("F2", "+ number : String", "+ number : String [7..2]", False),
    ("F4", "entity --> Class", "entity ..> Class", False),
    ("F5", "  interface SearchIndex\n}", "}\ninterface SearchIndex", False),
    ("F5", "Storefront --( SearchApi", "SearchApi )-- Storefront", True),
    ("F6", "then (no)", "then (yes)", False),
    ("F6", "start\n", "", False),
    ("F7", "findUser(email)", "findUser()", False),
    ("F7", "signIn ->> audit", "signIn -> audit", False),
    ("F7", "actor Shopper", 'actor "customer : Shopper" as Shopper', True),
    ("F8", "after(10 min)", "after(600 s)", True),
    ("F8", "[retries < maxRetries]", "[maxRetries > retries]", True),
    ("F8", "[retries < maxRetries]", "[retries > maxRetries]", False),
    ("F8", " / retries = retries + 1", "", False),
    ("F8", "start the timer", "do nothing", False),
    ("F8", "Running --> Succeeded : Completed", "state Finishing\nRunning --> Finishing : Wrap\nFinishing --> Succeeded\n"
     "Running --> Succeeded : Completed", True),
    ("F6", ":Run the unit tests;", ":Deploy the image;", False),
    ("F9", "batch -- cluster", "batch -- batch", False),
    ("S1", "id : String\n", "id : String [1]\n", True),
    ("S1", "timeToRestore = 1.5", "timeToRestore = 1.50", True),
    ("S1", "severity = critical", "severity = awful", False),
    ("S3", "bookingResponseTime <= 0.5", "0.5 >= bookingResponseTime", True),
    ("S3", "bookingResponseTime <= 0.5", "-bookingResponseTime <= 0.5", False),
    ("S4", "fleet.processingTime", "0.1", False),
    ("S3", "bookingResponseTime <= 0.5", "bookingResponseTime <= +0.5", True),
    ("S3", "bookingResponseTime <= 0.5", "bookingResponseTime <= " + "9" * 400, False),
    ("S4", "notifications.dispatchDelay", "20", False),
    ("S5", "bookingId : String\n", "bookingId : String [0..1]\n", False),
    ("S6", " / send UnlockCommand", "", False),
    ("S6", "after(reminderDelay) / send ReminderDue", "after(reminderDelay)", False),
    ("S6", "after(reminderDelay)", "after(48 h)", False),
    ("S6", "after(codeValidity - reminderDelay)", "after(24 h)", False),
    ("S6", "reminderDelay : Hours = 48", "reminderDelay : Hours = 48.0", True),
    ("S7", "MiB = 20\n", "MiB = 20.0\n", True),
    ("S8", "notificationDelay <= 45", "45 >= notificationDelay", True),
    ("S8", "notificationDelay <= 45", "notificationDelay <= 450", False),
    ("S9", "timeout : Minutes = 14", "timeout : Minutes = 16", False),
    ("S9", "after(timeout)", "after(14 min)", False),
    ("S9", "entry / send BlockCode, send ParcelUnsafe", "do / allow collection", False),
    ("S9", "memoryFootprint : MiB = 12", "memoryFootprint : MiB = 17", False),
]

# Each row is a diagram that the parser must reject, and part of the message.
SYNTAX = [
    ("class A\nA --> B", "B is not declared"),
    ("class A {\n  x : Integer", "A has no closing"),
    ("clas A", "cannot read 'clas A'"),
    ("class A\nclass A", "already declared"),
    ("participant a\na -> b : go()", "b is not a participant"),
    ("participant a\nalt yes\na -> a : go()", "has no 'end'"),
    ("state A\n[*] --> B", "the state B is not declared"),
    ("start\nif (x?) then (yes)\n:go;\nstop", "'if' has no 'endif'"),
    ("start\nfork\n:go;\nstop", "'fork' has no 'end fork'"),
    ("class A {\n  bad line here\n}", "is not an attribute or an operation"),
    ("class A {\n  {static}\n}", "has no attribute or operation"),
    ("class A {\n  x : Integer [7..2]\n}", "is not a multiplicity"),
    ("class A {\n  f(a : String)\n  f(b : String)\n}", "two operations f"),
    ('class A\nclass B\nA "5..1" -- B', "is not a multiplicity"),
]


def load(files: dict[str, str]) -> check.Report:
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, text in files.items():
            paths.append(pathlib.Path(folder) / name)
            paths[-1].write_text(text, encoding="utf-8")
        model = Model().load(*paths)
    report = check.Report(MODEL)
    for line in model.errors + model.conflicts:
        report.fail(line)
    if not model.errors:
        check.case_study.run(model, report)
    return report


def test_case_study_passes() -> None:
    assert not load({p.name: p.read_text() for p in MODEL.glob("*.puml")}).lines


def test_rules_find_planted_mistakes() -> None:
    texts = {p.name: p.read_text(encoding="utf-8") for p in sorted(MODEL.glob("*.puml"))}
    for view, old, new, expected in MISTAKES:
        name = next(n for n in texts if n.startswith(view))
        assert old in texts[name], f"{name} has no {old!r}"
        lines = load({**texts, name: texts[name].replace(old, new, 1)}).lines
        assert any(expected in line for line in lines), f"{view}: expected {expected!r}, got {lines}"


def test_parser_rejects_bad_syntax() -> None:
    for text, expected in SYNTAX:
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "bad.puml"
            path.write_text(f"@startuml Bad\n{text}\n@enduml\n", encoding="utf-8")
            errors = Model().load(path).errors
        assert any(expected in e for e in errors), f"{text!r}: expected {expected!r}, got {errors}"


def test_diagrams_that_contradict_each_other_are_reported() -> None:
    report = load({"a.puml": "@startuml A\nclass X {\n  n : Integer\n}\n@enduml\n@startuml B\nclass X {\n  n : String\n}\n@enduml\n"})
    assert any("X.n does not match" in line for line in report.lines)


def test_diagrams_can_leave_things_out() -> None:
    first = "@startuml A\nclass X {\n  + n : Integer = 1\n}\n@enduml\n"
    for line, contradicts in (("n : Integer", False), ("n", False), ("- n : Integer", True), ("n : Integer [1..1]", False), ("n : Integer [0..1]", False),
                              ("/n : Integer", True), ("n : Integer = 2", True)):
        report = load({"a.puml": first + f"@startuml B\nclass X {{\n  {line}\n}}\n@enduml\n"})
        found = any("X.n" in x and ("match" in x or "derived" in x) for x in report.lines)
        assert found == contradicts, f"{line}: {report.lines}"


def test_association_ends_agree_whichever_way_the_line_is_written() -> None:
    first = '@startuml A\nclass X\nclass Y\nX "x 1" -- "ys 0..*" Y\n@enduml\n'
    for line, contradicts in (('Y "ys *" -- "x 1..1" X', False), ('Y "ys 5" -- "x 1" X', True), ('X "x 1" -- "ys 2" Y', True)):
        report = load({"a.puml": first + f"@startuml B\nclass X\nclass Y\n{line}\n@enduml\n"})
        assert any("has the multiplicity" in x for x in report.lines) == contradicts, f"{line}: {report.lines}"


def test_repeating_a_manifestation_changes_nothing() -> None:
    texts = {p.name: p.read_text() for p in MODEL.glob("*.puml")}
    texts["z.puml"] = ("@startuml Z\nartifact LockerFirmwareImage\ncomponent LockerFirmware <<firmware>>\n"
                       "LockerFirmwareImage ..> LockerFirmware : <<manifest>>\n@enduml\n")
    assert not load(texts).lines


def test_verification_script_applies_the_shared_rules() -> None:
    for old, new in (("verdict = pass", "verdict = banana"), ("TR_04 ..> TC_04 : <<executes>>", ""),
                     ("subject = LockerFirmware\n  method", "subject = CodeCache\n  method")):
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for p in sorted(MODEL.glob("*.puml")):
                copy = pathlib.Path(folder) / p.name
                copy.write_text(p.read_text().replace(old, new))
                files.append(str(copy))
            result = subprocess.run([sys.executable, str(VERIFY), *files], capture_output=True, text=True)
        assert result.returncode == 1 and "rule " in result.stdout and not result.stderr, (old, result.stdout, result.stderr)


def test_notes_and_attributes_do_not_decide_the_kind_of_a_diagram() -> None:
    for text in ("class X\nnote right of X\nstate means a condition\nend note", "class X {\n  state : Integer\n}"):
        report = load({"a.puml": f"@startuml A\n{text}\n@enduml\n"})
        assert not any("syntax error" in x for x in report.lines), report.lines


def test_ambiguity_does_not_depend_on_the_order() -> None:
    lines = ["A --> B : Go [x]", "A --> A : Go"]
    for pair in (lines, lines[::-1]):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "a.puml"
            path.write_text("@startuml A1\nstate A\nstate B\n[*] --> A\nB --> [*]\n" + "\n".join(pair) + "\n@enduml\n")
            model = Model().load(path)
        report = check.Report(MODEL)
        check.case_study.check_state_machine(model, model.diagrams["A1"], report)
        assert any("can fire together" in x for x in report.lines), pair


def test_answers() -> None:
    for name, old, new, passes in ANSWERS:
        module = check.find_module(name)
        with tempfile.TemporaryDirectory() as folder:
            target = pathlib.Path(folder) / module.name
            shutil.copytree(module, target)
            shutil.copytree(target / "solution", target / "exercise", dirs_exist_ok=True)
            for f in list((target / "exercise").glob("*.puml")):
                if not (target / "solution" / f.name).exists():
                    f.unlink()
            changed = [f for f in sorted((target / "exercise").glob("*.puml")) if old in f.read_text()]
            assert changed, f"{name}: no solution has {old!r}"
            changed[0].write_text(changed[0].read_text().replace(old, new, 1))
            lines = check.check(target, "exercise").lines
        assert (not lines) == passes, f"{name}: {old!r} to {new!r}: {lines}"


def test_removing_a_behaviour_diagram_fails() -> None:
    for name, diagram in (("F6", "F6_Release"), ("F7", "F7_SignIn"), ("F8", "F8_JobLifecycle")):
        module = check.find_module(name)
        with tempfile.TemporaryDirectory() as folder:
            target = pathlib.Path(folder) / module.name
            shutil.copytree(module, target)
            path = next((target / "solution").glob("*.puml"))
            path.write_text(path.read_text().split(f"@startuml {diagram}")[0] + "@startuml Empty\nclass X\n@enduml\n")
            assert check.check(target, "solution").lines, name


def test_expressions() -> None:
    from evaluate import CannotEvaluate, evaluate
    for text in ("sum_parts()", "sum_parts(1)", "parts.1->sum()", "-true", "1e999 > 1", "f(1)", "[1]"):
        try:
            assert False, f"{text}: {evaluate(Model(), 'X', text)}"
        except CannotEvaluate:
            pass
    for text, expected in (("1=1", True), ("1 = 1", True), ("1<>2", True), ("1 <= 2", True), ("2>=3", False)):
        assert evaluate(Model(), "X", text) is expected, text


def test_verification_script() -> None:
    files = sorted(str(p) for p in MODEL.glob("*.puml"))
    result = subprocess.run([sys.executable, str(VERIFY), *files], capture_output=True, text=True)
    assert result.returncode == 0 and "doorOpenLatency = 1.02" in result.stdout, result.stdout
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder) / "PH03.puml"
        original = MODEL / "PH03_LogicalArchitecture.puml"
        copy.write_text(original.read_text().replace("actuationTime : Seconds = 0.8", "actuationTime : Seconds = 1.9"))
        changed = [str(copy) if f == str(original) else f for f in files]
        result = subprocess.run([sys.executable, str(VERIFY), *changed], capture_output=True, text=True)
    assert result.returncode == 1 and result.stdout.count("FAILS") == 2 and "2.12" in result.stdout, result.stdout


def test_show_commands_run() -> None:
    files = [str(p) for p in sorted(MODEL.glob("*.puml"))]
    for command in ("elements", "relations", "interfaces", "transitions", "messages", "trace"):
        result = subprocess.run([sys.executable, str(TOOLS / "show.py"), command, *files], capture_output=True, text=True)
        assert result.returncode == 0 and len(result.stdout.splitlines()) > 5, result.stderr


def test_readmes_give_the_number_of_problems() -> None:
    for module in check.all_modules():
        count = len(check.check(module, "exercise").lines)
        text = (module / "README.md").read_text(encoding="utf-8")
        assert re.search(rf"starting files? (has|have)\s+{count}\s+problems", text), f"{module.name} has {count} problems"


def test_links_in_the_text_lead_somewhere() -> None:
    for page in check.REPO_ROOT.rglob("*.md"):
        if ".venv" in page.parts:
            continue
        for link in re.findall(r"\]\(([^)#\s]+)", page.read_text(encoding="utf-8")):
            assert link.startswith("http") or (page.parent / link).exists(), f"{page}: {link}"


def main() -> int:
    failed = 0
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            try:
                test()
                print(f"PASS  {name}")
            except AssertionError as problem:
                failed += 1
                print(f"FAIL  {name}: {problem}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
