# S3: Requirements and quality attributes

UML has no requirement element, so ParcelHub adds one with its profile. This module shows how to record stakeholder needs
and system requirements, how to make a quality attribute measurable, and how to trace requirements to their source. It
walks through `PH02_Requirements.puml`.

## Learning objectives

After this module, you can:

- Separate stakeholder needs from system requirements.
- Record a requirement as a class with a stereotype and tags.
- Write a quality attribute as a constraint on the black box.
- Draw the derivation of requirements from needs.

## Kinds of requirement

| Kind | Example | How to record it |
| ---- | ------- | ---------------- |
| Stakeholder need | "Recipients want to collect a parcel in less than one minute." | `<<stakeholderNeed>>` |
| Functional requirement | "Open the correct compartment." | `<<systemRequirement>>`, with no constraint |
| Quality attribute | "Unlock within 2 seconds." | `<<systemRequirement>>`, with a constraint |
| Design constraint | "Do not store codes in clear text." | `<<systemRequirement>>`, with a Boolean constraint |

## Needs

```plantuml
class "SN-01 Quick collection" as SN_01 <<stakeholderNeed>> {
  .. tags ..
  id = "SN-01"
  text = "Recipients want to collect a parcel in less than one minute, at any time of day."
  stakeholder = Recipient
}
```

The name of the element is the identifier, with an underscore, because the course tools allow only letters, digits and
underscores in a name. A rule checks
that the name and the `id` match. The stakeholder must be an actor of the context view.

## System requirements

```plantuml
class "SR-04 Door open latency" as SR_04 <<systemRequirement>> {
  .. tags ..
  id = "SR-04"
  text = "The system shall unlock the compartment within 2 seconds after a valid code is entered."
  subject = ParcelHubSystem
  constraint = "doorOpenLatency <= 2"
}
```

The **subject** is the element that the requirement is about. The subject of a system requirement is the black box, so
that the requirement does not depend on a design.

The **constraint** is an expression in the style of OCL, on the subject. `doorOpenLatency` is an attribute of `ParcelHubSystem`, of type
`Seconds`. Written as an OCL invariant, it looks like this:

```text
context ParcelHubSystem inv SR_04:
doorOpenLatency <= 2
```

Strict OCL would reject it, because `Seconds` is a data type of the model and OCL defines `<=` for numbers. The course
tools treat the value as a number with a unit, as module [S1](../S1-method/README.md) explains. The result of a constraint
must be true or false.

A requirement with no constraint, such as SR-01, needs a test case (module S8).

## The ParcelHub system requirements

| ID | Name | Constraint |
| -- | ---- | ---------- |
| SR-01 | Collect with code | None |
| SR-02 | Code validity period | `codeValidity <= 72` |
| SR-03 | Notification delay | `notificationDelay <= 60` |
| SR-04 | Door open latency | `doorOpenLatency <= 2` |
| SR-05 | Offline operation | `offlineAutonomy >= 24` |
| SR-06 | API availability | `apiAvailability >= 0.995` |
| SR-07 | No clear-text codes | `not codesStoredInClear` |

## Derivation

```plantuml
SR_04 ..> SN_01 : <<deriveReqt>>
```

Read it as "SR-04 is derived from SN-01". The arrow points from the derived requirement to its source, because the derived
requirement depends on the source. If the need changes, look at SR-04 again.

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| The id and the name match, and the id is unique | A copy that nobody renamed |
| A need has a derived requirement | A need that the system ignores |
| A requirement is derived from a need | A requirement that nobody asked for |
| The text says "shall" | A statement that is not a requirement |
| The constraint names attributes of the subject | A limit on something that does not exist |

## Worked example

1. Draw `PH02_Derivation` in [`PH02_Requirements.puml`](../parcelhub/model/PH02_Requirements.puml). Which need has the most
   requirements?
2. Print the trace table:

   ```bash
   python tools/show.py trace part2-software-design/parcelhub/model/PH02_Requirements.puml
   ```

   The last two columns are empty, because module S8 fills them.
3. Change the constraint of SR-04 to `doorLatency <= 2`, and run `python tools/check.py --course`. The rule names the
   attribute that does not exist. Undo the change.

## Common mistakes

- A requirement that names a design element, such as "the Redis cache shall". Constrain the black box.
- Several limits in one requirement. Split it, so that each one can pass or fail alone.
- A limit with no unit. The type of the attribute gives the unit.
- A derivation arrow the wrong way round.

## Exercise

Carriers need a fast booking API. Open [`exercise/S3_requirements.puml`](exercise/S3_requirements.puml) and complete the
four TODOs: a need, an attribute of the black box, a requirement with a constraint, and the derivation.

Run `python tools/check.py S3`. The starting file has 6 problems. The solution is in
[`solution/S3_requirements.puml`](solution/S3_requirements.puml).

## Further reading

- Part 1 module [F4](../../part1-fundamentals/F4-packages-and-stereotypes/README.md), on stereotypes and OCL
- [SysML v1](https://www.omg.org/spec/SysML/1.7/), the profile of UML that the requirement stereotypes come from
