# Designing Software-Based Systems with UML

This training programme teaches software engineers, architects and technical leads how to design a software system with
UML. Part 1 teaches the notation from first principles. Part 2 applies it to one realistic software system, from the
first stakeholder need to automated checks in CI.

The diagrams are text, in PlantUML. You can review them in a pull request, and a checker reads them as one model. It
reports the places where two diagrams disagree.

The programme is self-contained. It needs no earlier UML knowledge. Every tool that it uses is free and open source.

## Who this programme is for

- Software engineers who read and draw UML diagrams at work and want to use them precisely.
- Architects who want diagrams that agree with each other, and that fail a check when they stop agreeing.
- Technical leads who must trace requirements to components, interfaces and tests.

Participants need basic programming experience and familiarity with Git. No previous UML knowledge is necessary.

## Learning outcomes

After the programme, a participant can:

1. Read and draw the UML diagrams that matter for software: class, object, package, component, use case, activity,
   sequence, state machine and deployment diagrams.
2. Explain the difference between a model and a diagram, and keep several diagrams of one model consistent.
3. Choose the right diagram for a question, and leave out the detail that does not answer it.
4. Extend UML with a profile, and record requirements, which UML does not have.
5. Model the architecture of a software system as components with provided and required interfaces.
6. Model workflows, interactions and lifecycles, and link each one to the element that owns it.
7. Trace requirements to design elements and tests, and check the claims against the design values in CI.

## Structure

The programme has two parts and a capstone project. Each module has a `README.md` with learning objectives,
explanations, worked examples, an exercise and a solution. Each exercise checks itself.

### Part 1: UML fundamentals

| Module | Topic |
| ------ | ----- |
| [F0](part1-fundamentals/F0-setup/README.md) | Set up the tools and check your first model |
| [F1](part1-fundamentals/F1-models-and-diagrams/README.md) | Models, diagrams and notation |
| [F2](part1-fundamentals/F2-classes/README.md) | Classes, data types, enumerations and objects |
| [F3](part1-fundamentals/F3-relationships/README.md) | Associations, composition, generalisation and dependencies |
| [F4](part1-fundamentals/F4-packages-and-stereotypes/README.md) | Packages, stereotypes, profiles and constraints |
| [F5](part1-fundamentals/F5-components/README.md) | Components, interfaces and ports |
| [F6](part1-fundamentals/F6-use-cases-and-activities/README.md) | Use cases and activities |
| [F7](part1-fundamentals/F7-sequences/README.md) | Sequence diagrams |
| [F8](part1-fundamentals/F8-state-machines/README.md) | State machines |
| [F9](part1-fundamentals/F9-deployment-and-automation/README.md) | Deployment, and checks in Python and CI |

### Part 2: Designing a software system

Part 2 uses one running case study, **ParcelHub**. ParcelHub is a network of smart parcel lockers. It has firmware in
each locker, a set of cloud services, an operator portal and APIs for courier companies and recipient apps. The model
is in [`part2-software-design/parcelhub`](part2-software-design/parcelhub/README.md).

Two companion courses model the same system with the same design values, so a reader can compare the approaches:

- [Designing Software-Based Systems with SysML v2](https://github.com/TokyoDanInJapan/sysml-software)
- [Describing Software-Based Systems with RDF](https://github.com/TokyoDanInJapan/rdf-software)

| Module | Topic | Case study file |
| ------ | ----- | --------------- |
| [S1](part2-software-design/S1-method/README.md) | A modelling method and a profile | `PH00_Profile.puml` |
| [S2](part2-software-design/S2-context-and-use-cases/README.md) | System context, stakeholders and use cases | `PH01_Context.puml` |
| [S3](part2-software-design/S3-requirements/README.md) | Requirements and quality attributes | `PH02_Requirements.puml` |
| [S4](part2-software-design/S4-logical-architecture/README.md) | Logical architecture: components and wiring | `PH03_LogicalArchitecture.puml` |
| [S5](part2-software-design/S5-interfaces-and-data/README.md) | Interfaces, APIs and data | `PH04_Interfaces.puml` |
| [S6](part2-software-design/S6-behaviour/README.md) | Behaviour: workflows, interactions and lifecycles | `PH05_Behaviour.puml` |
| [S7](part2-software-design/S7-deployment-and-variants/README.md) | Deployment and variants | `PH06_Deployment.puml` |
| [S8](part2-software-design/S8-verification/README.md) | Traceability and verification | `PH07_Verification.puml`, `scripts/verify_design.py` |
| [S9](part2-software-design/S9-capstone/README.md) | Capstone project | Your own extension, in `S9-capstone/exercise/` |

## Suggested schedule

The programme suits five days of instructor-led training, or ten half-day sessions spread over several weeks.

| Day | Morning | Afternoon |
| --- | ------- | --------- |
| 1   | F0, F1  | F2, F3 |
| 2   | F4, F5  | F6, F7 |
| 3   | F8, F9  | S1, S2 |
| 4   | S3, S4  | S5, S6 |
| 5   | S7, S8  | S9 capstone |

Most modules take about 90 minutes. F0 takes about 30 minutes. Ask participants to complete F0 before the first day if
they can.

## Tools

- **[Python](https://www.python.org/)** 3.12 or later runs the course tools. They use the standard library only.
- **[PlantUML](https://plantuml.com/)** draws the diagrams. It needs Java and Graphviz. The checks do not need it.
- **Git** for version control of the model.
- **GitHub Actions** for the checks on every pull request.

Module [F0](part1-fundamentals/F0-setup/README.md) explains how to install them.

`tools/check.py` runs the checks of a module. Run it from the repository root:

```bash
python tools/check.py F0                     # check your exercise in module F0
python tools/check.py F0 --target solution   # check the solution instead
python tools/check.py --course               # check the whole course, as CI does
```

`tools/show.py` prints what a model says, as text:

```bash
python tools/show.py elements part1-fundamentals/F1-models-and-diagrams/examples/*.puml
python tools/show.py transitions part1-fundamentals/F8-state-machines/examples/*.puml
python tools/show.py trace part2-software-design/parcelhub/model/*.puml
```

The tools read the part of PlantUML that the course teaches, and they are stricter than PlantUML on purpose.
[`tools/README.md`](tools/README.md) lists the syntax that they read.

## References

- [OMG UML 2.5.1 specification](https://www.omg.org/spec/UML/2.5.1/), the language standard
- [PlantUML language reference](https://plantuml.com/guide)
- [OMG OCL 2.4 specification](https://www.omg.org/spec/OCL/2.4/), the constraint language of UML

## Conventions

- Every diagram has a name, after `@startuml`, that is unique in the model.
- One element has one name in every diagram. The alias after `as` is the name, and the text in quotes is only a label.
- Prose uses British English. UML and PlantUML keywords keep their standard spelling.

## Assessment

Assess each participant on the capstone project (module S9), which has a rubric. The exercises of the modules give
formative feedback and are not graded.

## Contributing

To work through the exercises, fork the repository, as module [F0](part1-fundamentals/F0-setup/README.md) explains. To
report a mistake or suggest an improvement, see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licence

The course text, models and scripts are available under the [MIT licence](LICENSE).
