# S8: Traceability and verification

A model is useful when someone checks its claims. This module breaks system requirements down into software requirements,
records which element claims to satisfy each one, and adds the test cases. A script then checks every claim against the
design values, on every push. It walks through `PH07_Verification.puml`.

## Learning objectives

After this module, you can:

- Give a component its share of a system requirement, with a margin.
- Record claims with `<<satisfy>>` and tests with `<<verify>>`.
- Check the trace chain from each need to a test.
- Run the verification in CI, and watch a design change break a requirement.

## The trace chain

```text
Stakeholder need       SN_01   Quick collection
      ^ <<deriveReqt>>
System requirement     SR_04   Door open latency, at most 2 s        (ParcelHubSystem)
      ^ <<deriveReqt>>
Software requirement   SWR_02  Unlock path budget, at most 1.5 s     (LockerFirmware)
      ^ <<satisfy>>              ^ <<verify>>
Design element  LockerFirmware   Test case  TC_04  Door open latency test
```

With the chain, you can answer "which tests must run again if SR-04 changes?". Follow the arrows backwards.

## Software requirements

```plantuml
class "SWR-02 Unlock path budget" as SWR_02 <<softwareRequirement>> {
  .. tags ..
  id = "SWR-02"
  text = "The locker firmware shall unlock a door within 1.5 seconds of a valid code."
  subject = LockerFirmware
  constraint = "unlockLatency <= 1.5"
}

SWR_02 ..> SR_04 : <<deriveReqt>>
```

SR-04 allows 2 seconds. SWR-02 gives the firmware 1.5 seconds, which leaves 0.5 seconds for the hardware and for growth.
The subject is a component of the design.

## Claims

```plantuml
ParcelHubPlatform ..> SR_04 : <<satisfy>>
LockerFirmware ..> SWR_02 : <<satisfy>>
```

A claim can be wrong. If the requirement has a constraint, a script evaluates the constraint on the claiming element.
`ParcelHubPlatform` specialises `ParcelHubSystem`, so it can claim a requirement whose subject is the black box.

## Test cases

```plantuml
class "TC-04 Door open latency test" as TC_04 <<testCase>> {
  .. tags ..
  id = "TC-04"
  subject = LockerFirmware
  method = "test"
  procedure = "On a locker unit, enter 100 valid codes, and measure the time from the last key press to the lock release."
}

TC_04 ..> SWR_02 : <<verify>>
```

## Test runs

A test case says how to test. A **test run** says what happened:

```plantuml
class "TR-04 Run of TC-04" as TR_04 <<testRun>> {
  .. tags ..
  id = "TR-04"
  release = "1.0"
  system = "locker unit 0017"
  verdict = pass
  measured = 1.12
}

TR_04 ..> TC_04 : <<executes>>
```

The run names the release and the system that was tested. The measured value is in the unit of the attribute that the
requirement constrains, so 1.12 is the worst unlock latency in seconds. A rule compares it with the limit of 1.5, and
reports a verdict that does not match. The verdict is pass, fail, inconclusive or error. "Verified by TC-05" means only that a test exists. TC-05 has not run for
release 1.0, so nobody knows yet whether a locker survives 24 hours offline. The design value says that it should.

## Methods and subjects

The method is one of the classic four: test, inspection, analysis or demonstration. The subject of the test must be the
subject of the requirement, or a specialisation of it. TC-04 tests the firmware, so it verifies SWR-02. SR-04 is covered
through the derivation.

## Check the claims

```bash
python part2-software-design/parcelhub/scripts/verify_design.py part2-software-design/parcelhub/model/*.puml
```

```text
test   SR-01   ParcelHubPlatform: no constraint, test TC-01
holds  SR-04   ParcelHubPlatform: doorOpenLatency = 1.02. Constraint: doorOpenLatency <= 2
holds  SR-06   ParcelHubPlatform: apiAvailability = 0.9984. Constraint: apiAvailability >= 0.995
holds  SWR-02  LockerFirmware: unlockLatency = 1.02. Constraint: unlockLatency <= 1.5
...
pass     TC-04   verifies SWR-02: release 1.0, locker unit 0017, measured 1.12
not run  TC-05   verifies SR-05
...
10 claims, 0 failed. 4 tests, 0 failed, 1 not run
```

The exit status is 1 if a claim, a test run or a rule fails. With `--report`, the script writes a Markdown report, which CI keeps as an artefact
of the run.

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| A requirement has a claim | A requirement that nobody took on |
| A requirement has a constraint or a test case | A requirement that nothing checks |
| A claim is by the subject of the requirement | A claim by the wrong element |
| A claim holds | A design that misses its limit |
| A test case verifies a requirement with the same subject | A test of the wrong thing |
| A test run executes one test case, and its verdict fits its measurement | A result that belongs to nothing, or that nobody checked |

## Worked example

1. Run the script, and compare the values with the [case study README](../parcelhub/README.md).
2. Print the trace table with `python tools/show.py trace part2-software-design/parcelhub/model/*.puml`. Which requirements
   have no test case, and why is that allowed?
3. In your fork, raise `actuationTime` of `DoorDriver` from 0.8 to 1.9, as if a cheaper lock had arrived. Run the script:

   ```text
   FAILS  SR-04   ParcelHubPlatform: doorOpenLatency = 2.12. Constraint: doorOpenLatency <= 2
   FAILS  SWR-02  LockerFirmware: unlockLatency = 2.12. Constraint: unlockLatency <= 1.5
   ```

   The change is one number in one file. A reviewer sees a new lock. The check sees a broken requirement.

   TC-04 still says pass, because the run happened before the change. Run the tests again after a design change.

## Common mistakes

- A claim that nothing checks.
- A test case that verifies nothing.
- A software requirement with no system requirement behind it.
- A test of the whole system for the requirement of one component.

## Exercise

SR-03 allows 60 seconds for a notification. Open
[`exercise/S8_notification_budget.puml`](exercise/S8_notification_budget.puml) and complete the three TODOs: give the
cloud back end 45 of the 60 seconds, claim it, and add a test case.

Run `python tools/check.py S8`. The starting file has 7 problems. The solution is in
[`solution/S8_notification_budget.puml`](solution/S8_notification_budget.puml). Then add your file to the verification
script. With the solution, the script reports:

```text
holds  SWR-04  CloudBackend: notificationDelay = 20.6. Constraint: notificationDelay <= 45
```

## Further reading

- Module [S3](../S3-requirements/README.md), where the system requirements come from
- [`verify_design.py`](../parcelhub/scripts/verify_design.py) and [`evaluate.py`](../../tools/evaluate.py)
