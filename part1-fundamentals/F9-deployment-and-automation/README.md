# F9: Deployment, and checks in Python and CI

A deployment diagram says what runs where. This module introduces it, then shows how to read a model from Python, write a
rule of your own and run it on every pull request.

## Learning objectives

After this module, you can:

- Draw nodes, artifacts and communication paths.
- Say which component an artifact manifests.
- Tell a type of node from an instance of it.
- Read a model in Python, and write a rule that finds a mistake.
- Run the rules in CI.

## Concepts

### Artifacts

A component is a unit of design. An **artifact** is a file or an image that the build makes. The artifact **manifests** the
component:

```plantuml
artifact "order-service:3.1" as OrderServiceImage
component OrderService

OrderServiceImage ..> OrderService : <<manifest>>
```

One artifact can manifest several components, as a firmware image does.

### Nodes

A **node** runs artifacts. It is a device, such as a server or a board, or an execution environment, such as a cluster or
a database service:

```plantuml
node "web : WebServer" as web {
  artifact "storefront.tar" as StorefrontBundle
}
node "cluster : Cluster" as cluster {
  artifact "order-service:3.1" as OrderServiceImage
}

web "1..*" -- "1" cluster : HTTPS
```

An artifact inside a node is deployed on it. The line between nodes is a **communication path**. The label names the
protocol.

`web : WebServer` is an instance of the type `WebServer`, which a class diagram defines with the keyword `<<node>>`. Use
instances when you draw one environment, such as production. The test environment is another diagram with other
instances of the same types.

### Read a model in Python

The course tools read PlantUML into one model. You can use it too:

```python
model = Model().load(*(pathlib.Path(p) for p in sys.argv[1:]))
for component in model.of_kind("component"):
    print(f"{component.name}: {', '.join(sorted(model.provided(component.name))) or 'none'}")
```

| Call | Returns |
| ---- | ------- |
| `model.of_kind("artifact")` | Every element of a kind |
| `model.get("OrderService")` | One element, or `None` |
| `model.rels(src=..., dst=..., stereotype=...)` | The relationships that match |
| `model.provided(name)`, `model.required(name)` | The interfaces of a component |
| `model.parts(name)` | The parts of a class, as roles and types |
| `model.diagrams` | The diagrams, with their messages, states and transitions |

### Rules

A rule is a function that returns a list of problems. A good message names the element and says what to do. Write a rule
when a review finds the same mistake twice. Test each rule with a model that breaks it and one that does not. A rule
that has never failed may not work.

### Rules in CI

[`.github/workflows/course-check.yml`](../../.github/workflows/course-check.yml) runs the checks on every push and pull
request. Its second job asks PlantUML to read every diagram, draws the case study and keeps the images. Nobody commits a
generated image, so an image can never be older than its text.

## Worked example

1. Draw [`examples/F9_shop.puml`](examples/F9_shop.puml).
2. Run the script on the model of module F5:

   ```bash
   python part1-fundamentals/F9-deployment-and-automation/examples/list_provided.py part1-fundamentals/F5-components/examples/F5_shop.puml
   ```

   ```text
   Storefront: none
   Mailer: OrderEvents
   StockService: StockApi
   Ordering: OrderApi
   OrderService: OrderApi
   OrderStore: OrderRecords
   ```

3. Change the script to print the required interfaces as well.

## Common mistakes

- Components directly on nodes. Put artifacts there, and say what they manifest.
- Types and instances mixed in one diagram, so that a reader cannot tell them apart. UML allows the mixture. `Cluster` is a
  type, and `cluster : Cluster` is one cluster.
- A node for every container replica. Draw what the decision needs.
- A rule with no test.

## Exercise

1. Open [`exercise/F9_exercise.puml`](exercise/F9_exercise.puml) and complete TODOs 1 to 4. They deploy the search feature
   of module F5.
2. Open [`exercise/rule.py`](exercise/rule.py) and complete TODO 5. The rule finds artifacts that manifest no component.
   The check runs your rule on the models in [`checks/cases/`](checks/cases/).

Run `python tools/check.py F9`. The starting files have 7 problems. The solution is in [`solution/`](solution/).

## Further reading

- [PlantUML deployment diagrams](https://plantuml.com/deployment-diagram)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 19 (deployments)
- [`rules.py`](../../part2-software-design/parcelhub/rules.py), the rules of the case study
