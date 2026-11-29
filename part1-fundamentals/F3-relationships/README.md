# F3: Associations, composition, generalisation and dependencies

Relationships carry most of the meaning of a class diagram. This module explains the six that you need, and how to choose
between them.

## Learning objectives

After this module, you can:

- Draw an association with roles and multiplicities, and read it in both directions.
- Choose between association, aggregation and composition.
- Use generalisation and realisation, and tell them apart.
- Use a dependency for the weakest link.
- Show navigability when it matters.

## Concepts

### The six relationships

| Relationship | PlantUML | Meaning |
| ------------ | -------- | ------- |
| Association | `A -- B` | Objects of A and B know each other over time |
| Aggregation | `A o-- B` | A groups objects of B, which can also exist alone |
| Composition | `A *-- B` | A owns its Bs. Each B has at most one owner at a time |
| Generalisation | `A --\|> B` | Every A is a B |
| Realisation | `A ..\|> B` | A implements the interface B |
| Dependency | `A ..> B` | A change in B can force a change in A |

### Roles and multiplicities

```plantuml
Customer "customer 1" -- "orders 0..*" Order
```

Read each end from the other side. A customer has any number of orders, which it calls `orders`. An order has exactly one
customer, which it calls `customer`.

| Multiplicity | Meaning |
| ------------ | ------- |
| `1` | Exactly one |
| `0..1` | None or one |
| `1..*` | At least one |
| `0..*` or `*` | Any number |
| `12..60` | From 12 to 60 |

PlantUML has one label at each end. In this programme, the label holds the role and the multiplicity, with a space
between them. UML draws the two on opposite sides of the line.

A role becomes a name that expressions can use. Module S4 writes `locker.codeCache.retention`, which follows two roles
to an attribute.

### Association, aggregation or composition

Ask two questions:

1. Does the part have at most one whole at a time?
2. Does deleting the whole delete the parts that it contains at that moment?

If both answers are yes, use composition. `Order *-- OrderLine` is a composition, because an order line belongs to one
order and disappears with it. If either answer is no, use an association.

UML lets you take a part out before you delete the whole, and the part then survives. The multiplicity at the end of the
whole says whether a part can be without one. Write `1` there if a part always needs an owner. The rule is about objects.
Two classes can both be composed of the class `Address`, because each address object still has one owner.

UML gives shared aggregation no precise meaning. Use it rarely, for a grouping that readers would expect to see, such as
a category and its products. A plain association is never wrong.

### Generalisation and realisation

`Card --|> PaymentMethod` says that every card is a payment method, so a card can stand wherever a payment method can.
It inherits the features of the general class.

`Order ..|> Printable` says that `Order` implements the operations of the interface. An interface says what can be asked,
and holds no state. Prefer realisation when you only need the contract.

### Dependency

A dependency says that one element needs another, without a link that lasts. A parameter type or a local call is a
dependency. Add a keyword to say what kind: `Order ..> PdfWriter : <<use>>`.

### Navigability

An arrowhead on an association shows that objects at one end can reach objects at the other.
`OrderLine --> Product` says that a line knows its product. The product does not need to know its lines. Show
navigability when it is a decision. Leave the arrowhead out when it is open.

## Worked example

Open [`examples/F3_shop.puml`](examples/F3_shop.puml) and list its relationships:

```bash
python tools/show.py relations part1-fundamentals/F3-relationships/examples/F3_shop.puml
```

1. Read each association aloud in both directions.
2. Why is `Order *-- OrderLine` a composition, and `Category o-- Product` not?
3. Change `"lines 1..*"` to `"lines 0..*"`. What is now possible in the shop that was not possible before?

## Common mistakes

- Composition for anything that "has" something. A team has engineers, but an engineer survives the end of the team.
- A multiplicity at the wrong end. Read the line aloud to check it.
- Generalisation to reuse code. If "every A is a B" sounds wrong, use an association.
- Association lines between almost all classes. Use a dependency where no link lasts, or leave the line out.

## Exercise

Open [`exercise/F3_exercise.puml`](exercise/F3_exercise.puml). It records who looks after which software. Add the six
relationships.

Run `python tools/check.py F3`. The starting file has 6 problems. The solution is in
[`solution/F3_solution.puml`](solution/F3_solution.puml).

## Further reading

- [PlantUML class diagrams](https://plantuml.com/class-diagram), on relationships
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 11.5 (associations)
