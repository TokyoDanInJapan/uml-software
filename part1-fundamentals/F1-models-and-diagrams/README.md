# F1: Models, diagrams and notation

UML is a language for describing software systems with diagrams. This module explains the idea that the rest of the
programme depends on. A **model** is everything that you say about the system, and a **diagram** is one view of the
model. Several diagrams can show the same element, so they must agree.

## Learning objectives

After this module, you can:

- Say what UML is for, and what it is not for.
- Tell a model from a diagram.
- Choose a diagram for a question.
- Find the places where two diagrams of one model contradict each other.

## Concepts

### What UML is

The Unified Modeling Language is a standard of the Object Management Group (OMG). Version 2.5.1 is current. It defines
kinds of element, such as class and state, what they mean, and how to draw them.

People use UML in two ways:

| Use | Purpose | How exact |
| --- | ------- | --------- |
| Sketch | Explain an idea on a whiteboard | Leave out anything that does not help |
| Specification | Record decisions that a team relies on | Precise enough to check |

Both are good uses. This programme teaches the second, because it needs the rules.

### Model and diagram

The class `Order` is one element of the model. A diagram shows some of its features, and another diagram shows others:

```plantuml
@startuml F1_Structure
class Order {
  number : String
  + place()
}
...
@startuml F1_Payment
class Order {
  totalPence : Integer
}
```

The model says that an order has a number, a total and an operation. Neither diagram says so alone. A diagram is allowed
to leave something out. A diagram is not allowed to contradict another one.

PlantUML only draws. It does not know that two diagrams show the same element. The course checker does: it merges the
diagrams into one model, and the same name means the same element.

### The diagrams of UML

UML 2.5.1 defines 14 kinds of diagram. This programme uses the ones that software teams use most:

| Kind | Question | Module |
| ---- | -------- | ------ |
| Class | What things exist, and how are they related? | F2, F3 |
| Object | What does one example look like? | F2 |
| Package | How is the model or the code grouped? | F4 |
| Profile | How does this team extend UML? | F4 |
| Component | Which parts does the software have, and how do they connect? | F5 |
| Use case | Who wants what from the system? | F6 |
| Activity | Which steps happen, in which order? | F6 |
| Sequence | Which messages pass between the parts, over time? | F7 |
| State machine | How does one thing react to events over its life? | F8 |
| Deployment | What runs where? | F9 |

The first five and the deployment diagram show **structure**. The others show **behaviour**. The programme leaves out
the composite structure, communication, interaction overview and timing diagrams.

### The words that the examples use

Later modules explain these words in full. For now, you need one sentence about each:

| Word | Meaning | Module |
| ---- | ------- | ------ |
| Attribute | A value that objects of a class have, such as `number : String` | F2 |
| Operation | Something that you can ask of an object, such as `place()` | F2 |
| Interface | A named list of operations, with no implementation | F5 |
| Realises, `..\|>` | The class implements the operations of the interface | F3 |
| Uses, `..>` with `<<use>>` | The class needs the interface | F3 |

### Types and lifelines

A sequence diagram shows individuals, not types. `order : Order` is an individual called `order`, of type `Order`:

```plantuml
participant "order : Order" as order
participant "payments : PaymentService" as payments

order -> payments : charge(orderNumber, pence)
```

The type and the operation must exist in the structure. Here `PaymentService` realises `PaymentApi`, which has the
operation `charge`. The diagrams agree.

### What UML does not do

- UML has no requirement element. Module F4 shows how to add one.
- UML does not say which diagrams you need, or in which order. A method says so. Module S1 gives one.
- A UML tool that only draws does not check anything. Add checks of your own, as this programme does.

## Worked example

1. Draw [`examples/F1_shop.puml`](examples/F1_shop.puml), and look at the three diagrams.
2. List the elements of the model:

   ```bash
   python tools/show.py elements part1-fundamentals/F1-models-and-diagrams/examples/F1_shop.puml
   ```

   ```text
   name            kind       stereotypes  diagrams
   Customer        class                   F1_Structure
   Order           class                   F1_Payment, F1_Structure
   PaymentService  class                   F1_Payment
   PaymentApi      interface               F1_Payment, F1_Structure
   ```

   There are four elements, although the two class diagrams draw six shapes. `Order` and `PaymentApi` appear twice.
3. In `F1_Payment`, add `number : Integer` to `Order`. The check reports that the two diagrams disagree about its type.
   Undo the change.

## Common mistakes

- One diagram that shows everything. Draw several small diagrams, each for one question.
- Two names for one element, such as `OrderService` and `Order service`. They become two elements.
- A diagram with no question. If you cannot say what it answers, leave it out.
- A message in a sequence diagram that no type can receive.

## Exercise

Open [`exercise/F1_exercise.puml`](exercise/F1_exercise.puml). Its three diagrams describe one model, but they contradict
each other in five places. The comments at the top say what the team decided. Make the diagrams agree.

Run `python tools/check.py F1`. The starting file has 6 problems, because one of the five mistakes causes several. The
solution is in [`solution/F1_solution.puml`](solution/F1_solution.puml).

## Further reading

- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), annex A, for the kinds of diagram
- Module [S1](../../part2-software-design/S1-method/README.md), for a method that says which diagrams to draw
