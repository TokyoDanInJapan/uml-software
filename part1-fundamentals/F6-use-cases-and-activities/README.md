# F6: Use cases and activities

A use case says what an actor wants from the system. An activity says which steps achieve it. This module introduces both,
and shows how an activity refines a use case.

## Learning objectives

After this module, you can:

- Draw actors, use cases and the boundary of the system.
- Use `<<include>>` and `<<extend>>`, with the arrows the right way round.
- Draw an activity with decisions, forks and partitions.
- Say which partition performs each action.

## Concepts

### Use cases

```plantuml
actor Shopper
actor "Card processor" as CardProcessor
rectangle "Web shop" as WebShop {
  usecase "Place an order" as PlaceOrder
}

Shopper -- PlaceOrder
PlaceOrder -- CardProcessor
```

An **actor** is a role outside the system: a person, another system or a clock. A **use case** is a result that an actor
values. The rectangle is the **subject**, which is the system. Draw actors outside it and use cases inside it.

Name a use case with a verb and an object, from the actor's side. "Place an order" is a use case. "Press the buy button"
is a step, and "Order database" is a part.

The diagram is only an index. The value is in the text: for each use case, write the goal, the main steps and what can go
wrong.

### Include and extend

| Relationship | Arrow | Meaning |
| ------------ | ----- | ------- |
| `<<include>>` | `PlaceOrder ..> SignIn` | Placing an order always signs in |
| `<<extend>>` | `RedeemVoucher ..> PlaceOrder` | Redeeming a voucher sometimes adds to placing an order |

The two arrows point in opposite directions. Each one points from the use case that mentions the other. `PlaceOrder`
knows `SignIn`. `PlaceOrder` does not know that vouchers exist.

### Activities

```plantuml
|OrderService|
start
:Validate the order;
if (Is everything in stock?) then (no)
  |Storefront|
  :Show what is out of stock;
else (yes)
  fork
    |StockService|
    :Reserve the stock;
  fork again
    |PaymentService|
    :Charge the card;
  end fork
endif
stop
```

| Notation | Name | Meaning |
| -------- | ---- | ------- |
| `:Text;` | Action | One step |
| `if ... else ... endif` | Decision and merge | One branch runs. Label every branch |
| `fork ... end fork` | Fork and join | All branches run, and the join waits for all of them |
| `\|Name\|` | Partition, or swimlane | Who performs the actions that follow |
| `start`, `stop` | Initial node and activity final node | Where the activity begins and ends |

A fork says that the order of the branches does not matter. In code, it can be threads, asynchronous calls or messages on
a queue.

Name each partition after an element of the structure. The activity then says which component is responsible for each
step, and a check can compare it with the architecture.

### From use case to activity

The use case is the view of the actor. The activity is the view of the system. `F6_PlaceOrder` refines the use case
`PlaceOrder`. Draw an activity when the order of the steps is not obvious. Most use cases need only text.

## Worked example

Open [`examples/F6_shop.puml`](examples/F6_shop.puml).

1. Name the actors of "Place an order". Which one starts it?
2. Read the two `<<include>>` arrows and the `<<extend>>` arrow aloud as sentences.
3. In the activity, find the two actions that can run at the same time. What waits for both?
4. What happens if the card is refused? The activity does not say. Add a decision after the join.

## Common mistakes

- An actor for a part of the system, such as the database.
- A chain of use cases that include each other. Use cases are goals, so write the steps as text.
- An `<<extend>>` arrow that points the wrong way. Read it as "adds to".
- A decision with a branch that has no label.
- A decision whose branches cross. Write the branch that goes to the left first.
- A fork without a join, so that nobody knows when the work is done.

## Exercise

Open [`exercise/F6_exercise.puml`](exercise/F6_exercise.puml). A team releases software. Complete the use case diagram and
the activity.

Run `python tools/check.py F6`. The starting file has 11 problems. The solution is in
[`solution/F6_solution.puml`](solution/F6_solution.puml).

## Further reading

- [PlantUML use case diagrams](https://plantuml.com/use-case-diagram) and
  [activity diagrams](https://plantuml.com/activity-diagram-beta)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 15 (activities) and clause 18 (use cases)
