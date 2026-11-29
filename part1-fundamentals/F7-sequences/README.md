# F7: Sequence diagrams

A sequence diagram shows how parts of a system work together in one scenario. Time runs from top to bottom, and each arrow
is a message. This module shows how to draw one, and how to keep it consistent with the structure.

## Learning objectives

After this module, you can:

- Draw lifelines with types, and messages between them.
- Choose between a call, a signal and a reply.
- Use combined fragments for choices, loops and parallel work.
- Check that each receiver has the operation that a message names.

## Concepts

### Lifelines and messages

```plantuml
actor Shopper
participant "orders : OrderService" as orders
participant "payments : PaymentService" as payments

Shopper -> orders : placeOrder(basketId)
orders -> payments : charge(orderNumber, pence)
payments --> orders : accepted
orders --> Shopper : order number
```

A **lifeline** is one individual that takes part. Its label is `name : Type`, as for an object.

| Message | Arrow | Meaning |
| ------- | ----- | ------- |
| Synchronous call | `->` | The sender waits for the reply |
| Asynchronous signal | `->>` | The sender continues at once |
| Reply | `-->` | The result of a call |

The message name is the name of an operation or a reception. A bar on a lifeline, drawn with `activate` and `deactivate`,
shows when it is busy.

### Combined fragments

```plantuml
alt the card is accepted
  orders ->> mailer : OrderPlaced(orderNumber)
  orders --> Shopper : order number
else the card is refused
  orders --> Shopper : refused
end
```

| Fragment | Meaning |
| -------- | ------- |
| `alt ... else` | One of the operands happens, according to its guard |
| `opt` | The content happens, or nothing does |
| `loop` | The content repeats |
| `par ... else` | The operands happen at the same time, in any interleaving |
| `break` | The content happens, and the rest of the enclosing fragment does not |
| `ref` | Another sequence diagram goes here |

### One scenario at a time

A sequence diagram with five nested fragments is a program in a bad language. Draw the main scenario. Draw another
diagram for each important exception. If you want to show all the paths, an activity diagram is better.

### Agree with the structure

Three questions connect a sequence diagram to the rest of the model:

1. Does the type of each lifeline exist?
2. Does the receiver provide an interface with the operation that the message names?
3. Does the sender require that interface?

In the example, `PaymentService` realises `PaymentApi`, which has `charge`, and `OrderService` uses `PaymentApi`. The
rules of Part 2 ask all three questions of every sequence diagram.

## Worked example

Open [`examples/F7_checkout.puml`](examples/F7_checkout.puml), draw it, and print its messages:

```bash
python tools/show.py messages part1-fundamentals/F7-sequences/examples/F7_checkout.puml
```

1. For each message that is not a reply, find the interface that has it.
2. Why is `OrderPlaced` asynchronous?
3. What does the shopper see if the mailer is down? Would a synchronous call change the answer?
4. Draw a second diagram for a payment service that does not answer within 5 seconds.

## Common mistakes

- `->` for an event. Use `->>`, and check that the interface marks it as a signal.
- A reply that answers nothing, or a call whose result is needed but has no reply.
- Messages that describe instead of name, such as "does the payment". Use the name of the operation.
- Internal steps as messages from a lifeline to itself. Use an activity diagram.

## Exercise

Open [`exercise/F7_exercise.puml`](exercise/F7_exercise.puml). Draw how a shopper signs in, from the contracts in the
first diagram.

Run `python tools/check.py F7`. The starting file has 7 problems. The solution is in
[`solution/F7_solution.puml`](solution/F7_solution.puml).

## Further reading

- [PlantUML sequence diagrams](https://plantuml.com/sequence-diagram)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 17 (interactions)
