# S9: Capstone project

In the capstone project, you add one new feature to ParcelHub and carry it through every view, from the stakeholder need to
a test case. The project tests whether you can apply the whole method on your own. Work alone or in pairs. Plan for one
day. The feature is the same as in the capstones of the
[SysML v2 course](https://github.com/TokyoDanInJapan/sysml-software) and the
[RDF course](https://github.com/TokyoDanInJapan/rdf-software), so you can compare the designs.

## The feature: temperature-controlled compartments

A grocery chain wants to deliver chilled food to ParcelHub lockers. Some lockers will have refrigerated compartments. The
food must stay between 2 °C and 8 °C until the recipient collects it. If the temperature leaves that range for more than 15
minutes, the parcel is unsafe. The grocery chain must then be told, and the recipient must not be able to collect the
parcel.

## Deliverables

Put your files in [`exercise/`](exercise/), in as many PlantUML files as you like. Do not edit the case study files, so
that every participant starts from the same base. Start from [`exercise/S9_capstone.puml`](exercise/S9_capstone.puml).

Use two names from this brief, so that the checker can find your work: `GroceryChain` for the grocery chain, and
`TemperatureMonitor` for the temperature monitoring component. Choose every other name yourself.

| Step | View | What to deliver | Module |
| ---- | ---- | --------------- | ------ |
| 1 | Context | The grocery chain as an actor. A use case for chilled delivery. Any new external interface. | S2 |
| 2 | Requirements | At least one stakeholder need and three system requirements. At least two of them have a constraint. | S3 |
| 3 | Logical architecture | The temperature monitor in the locker firmware, and any cloud changes. A derived attribute for each new property. | S4 |
| 4 | Interfaces and data | New interfaces and at least one new data type. | S5 |
| 5 | Behaviour | A state machine with a timeout that meets the 15-minute rule. A change to a workflow, if collection or deposit changes. | S6 |
| 6 | Deployment | Refrigeration as a variation point. A configuration that uses it. | S7 |
| 7 | Verification | At least one software requirement. Claims. At least one test case. | S8 |
| 8 | Review | A `README.md` in your folder, with your design decisions and open questions. | All |

## Hints

- Start from the need and the system requirements. They decide what the rest of the model must show.
- "Between 2 °C and 8 °C" is two requirements, each with one limit. Define a data type for degrees Celsius.
- Add the new attributes to `ParcelHubSystem` and `ParcelHubPlatform` in your own diagrams. The same name is the same
  element, so the attributes add up.
- Ask where the decision "this parcel is unsafe" is made. If the locker makes it, the rule works offline. If the cloud makes
  it, the locker must report every reading. Record your choice and the reason.
- A new variation point is a decision that every configuration must make. Add a diagram with the heading
  `mainframe deployment CityNetwork` to make it for the city network, and do the same for the campus network.
- The memory of the firmware is the sum of its parts, so your new part counts. The budget is 256 MiB.
- A state that says "refuse collection" refuses nothing. Show which message goes to which component, and why the collection
  workflow then stops.
- Follow the alert from the locker to the grocery chain. Each step needs an interface.

## Check your work

1. Run `python tools/check.py S9`. It checks that each deliverable is there, and applies every rule of the case study to
   your files. The starting file has 16 problems.
2. Check your claims with the verification script:

   ```bash
   python part2-software-design/parcelhub/scripts/verify_design.py part2-software-design/parcelhub/model/*.puml part2-software-design/S9-capstone/exercise/*.puml
   ```

3. Draw every diagram with PlantUML, and look at it. A diagram that is hard to read needs to be two diagrams.
4. Open a pull request in your fork, as in module [F0](../../part1-fundamentals/F0-setup/README.md). Ask another
   participant to review it with the checklist below.

A reference design is in [`solution/`](solution/). Look at it after you finish.

## Review checklist

The checker cannot answer these questions:

- Does each requirement say something that the stakeholder would recognise?
- Does each diagram answer one question, and can you say which?
- Are the design values estimates or measurements, and does a comment say so?
- Which message makes the locker refuse the code, and which component acts on it? Would the refusal still work if you
  deleted that message?
- Does the state machine handle each event in each state, or say why it ignores one?
- Does the test procedure test the requirement, or only exercise the component?
- Does the review file give the alternatives, and the reasons against them?

## Assessment rubric

Score each criterion from 0 to 3. The maximum score is 24.

| Criterion | 0 | 1 | 2 | 3 |
| --------- | - | - | - | - |
| Model validity | Does not parse | Parses, rules fail | Rules pass, deliverables missing | All checks pass |
| Requirements | Missing | Text only | Constraints, some not measurable | Measurable, traced to needs |
| Architecture | Missing | Components with no interfaces | Interfaces, some gaps | Complete, with delegation and derived attributes |
| Interfaces and data | Missing | Names only | Operations and types, some calls that are really events | Consistent contracts with protocols |
| Behaviour | Missing | Not linked to an owner | Linked, some events unhandled | Complete, with the timeout |
| Deployment and variants | Missing | Nodes only | Artifacts, no variation point | Variation point, and every configuration decided |
| Verification | Missing | Claims only | Claims and tests, not checked | Claims and tests, checked against the design values |
| Design rationale | Missing | Lists decisions | Explains decisions | Explains decisions, alternatives and open questions |

A score of 16 or more is a pass. A score of 21 or more shows that the participant can lead a modelling effort on a real
project.

## After the programme

Apply the method to your own system:

1. Model the context and the system requirements first. Review them with the people who own the requirements.
2. Add the components and the interfaces for the part of the system that changes most often.
3. Put the model in the same repository as the code, and review model changes in pull requests.
4. Write a rule each time that a review finds the same mistake twice.
