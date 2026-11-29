# S1: A modelling method and a profile

Part 1 taught the diagrams one at a time. Part 2 uses them together on one system, ParcelHub. This module gives the method
that the rest of Part 2 follows: which views to draw, how to name things, how to keep the views consistent and how to
extend UML with a profile. It walks through `PH00_Profile.puml`.

## Learning objectives

After this module, you can:

- Decide what belongs in a model of a software system, and what to leave to the code.
- Organise a model into views, with one file for each view.
- Keep one name for one element in every diagram.
- Define a profile with stereotypes, tags and data types.
- Extend the profile for a new concern.

## ParcelHub

ParcelHub is a made-up network of parcel lockers. A courier company books a compartment through an API. A courier puts the
parcel in, and the recipient gets a pickup code by SMS. The recipient types the code on the touchscreen, and the door
opens. The software runs in the lockers, in the cloud and in the browsers of the operators. The
[case study README](../parcelhub/README.md) has more detail.

## What goes in the model

Put a thing in the model if a team **owns** it, **deploys** it, **depends** on it or must **check** it: components,
interfaces, requirements, nodes, tests and the links between them. Leave private classes, functions and configuration
values to the code. If the model changes each time that someone refactors a class, it is too detailed.

## Views

Each view answers one set of questions, and has a file of its own:

| View | Questions | Diagrams | Module |
| ---- | --------- | -------- | ------ |
| Profile | What do our own words mean? | Profile | S1 |
| Context | Who uses the system, and why? | Use case, component, sequence | S2 |
| Requirements | What must the system do, and how well? | Class | S3 |
| Logical architecture | Which components exist? How do they connect? | Class, component | S4 |
| Interfaces and data | What does each contract say? | Class | S5 |
| Behaviour | In which order do things happen? How does a component react? | Activity, sequence, state machine | S6 |
| Deployment | What runs where, in each configuration? | Deployment, class | S7 |
| Verification | Does the design meet the requirements? | Class | S8 |

Start with the context and the requirements. Add another view when it helps you make or check a decision.

## Keep the views consistent

The classic weakness of UML is that diagrams drift apart. Three rules keep the ParcelHub views together:

1. **One name for one element.** `AccessControl` has that name in a class diagram, a component diagram, a partition of an
   activity and the type of a lifeline. The text in quotes is a label and can differ.
2. **Every diagram states its subject.** `mainframe` draws the UML diagram frame, with its heading. The heading of a
   behaviour diagram names its owner, such as `mainframe stm BookingService::ParcelLifecycle`.
3. **Rules compare the views.** [`rules.py`](../parcelhub/rules.py) merges all the diagrams into one model. It reports, for
   example, a message that its receiver cannot take, or a component that no artifact contains. CI runs it on every push.

## The profile

`PH00_Profile.puml` defines the stereotypes that ParcelHub uses:

```plantuml
abstract class softwareComponent <<stereotype>> {
  technology : String
  owningTeam : String
}
class firmware <<stereotype>>
class service <<stereotype>>

softwareComponent --> Component : <<extension>>
firmware --|> softwareComponent
service --|> softwareComponent
```

`<<service>>` specialises `softwareComponent`, so it extends `Component` and has the two tags. A component that is marked
`<<service>>` must give a technology and an owning team. `softwareComponent` is abstract, so a component always has a
more specific kind.

| Stereotypes | Extend | Purpose |
| ----------- | ------ | ------- |
| `firmware`, `service`, `gateway`, `webApp`, `dataStore` | Component | The kind of component, its technology and its team |
| `systemOfInterest` | Component | The black box |
| `embeddedBoard`, `cluster`, `server`, `managedService`, `network`, `variationPoint` | Node | Where software runs |
| `https`, `mqtt`, `tcp`, `eventBus`, `inProcess`, `gpio` | Interface | The protocol |
| `stakeholderNeed`, `systemRequirement`, `softwareRequirement`, `testCase`, `testRun` | Class | Requirements and tests |
| `deriveReqt`, `satisfy`, `verify`, `executes` | Dependency | Trace links |

The checker reads this file. A stereotype that it does not define, a missing tag, a tag whose value does not fit
its type or a stereotype on the wrong kind of element is reported.

## Quantities

UML has no units. ParcelHub defines a data type for each unit: `Seconds`, `Hours`, `MiB` and `Ratio`. An attribute then
shows its unit, as in `processingTime : Seconds = 0.05`. UML gives a data type
no arithmetic, so the course tools add some. They report an expression that adds or compares two units, or whose result
does not fit the declared type. They do not convert units. SysML v2 has quantities in the language, and converts them.

## Compare with the companion courses

| UML | SysML v2 | RDF |
| --- | -------- | --- |
| Class, component | `part def` | Class in the vocabulary |
| Stereotype with tags | `metadata def` | Ordinary properties |
| Data type for a unit | `ISQ` quantities with units | `qudt:hasUnit` on the property |
| Derived attribute with an expression | `attribute x = ...` | SPARQL query |
| Profile for requirements | `requirement def` is built in | Classes in the vocabulary |
| `rules.py` | Checks in the editor | SHACL shapes |

UML has the widest use of the three, and the loosest meaning. The profile and the rules make it precise.

## Worked example

1. Draw [`PH00_Profile.puml`](../parcelhub/model/PH00_Profile.puml). Follow the path from `cluster` to its metaclass.
2. List the elements of the case study:

   ```bash
   python tools/show.py elements part2-software-design/parcelhub/model/*.puml
   ```

3. In a copy of your branch, delete `owningTeam = "Security"` from `AccessCodeService` in
   `PH03_LogicalArchitecture.puml`. Run `python tools/check.py --course`. The first lines report the missing tag. Undo
   the change.

## Common mistakes

- A model that mirrors the code. Model what a team owns, deploys, depends on or checks.
- A stereotype for every idea. Add one when a rule or a reader needs it.
- A unit in a comment only. Make it the type.
- Two names for one component in two views.

## Exercise

The operations team wants to record incidents in the model, so that an outage links to a component. Open
[`exercise/S1_incidents.puml`](exercise/S1_incidents.puml) and complete the three TODOs:

1. Add the stereotype `incident`, with four tags.
2. Add the enumeration `Severity`.
3. Record incident INC-0042. Remove the placeholder class.

Run `python tools/check.py S1`. The check applies the rules for the profile too. The starting file has 11 problems. The
solution is in [`solution/S1_incidents.puml`](solution/S1_incidents.puml).

## Further reading

- Part 1 module [F4](../../part1-fundamentals/F4-packages-and-stereotypes/README.md)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 12.3 (profiles)
