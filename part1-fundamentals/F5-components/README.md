# F5: Components, interfaces and ports

A component is a part of the system that can be replaced by another one with the same interfaces. This module shows how
to say what a component offers and what it needs, how to open it and show its parts, and how a port connects the outside
with the inside.

## Learning objectives

After this module, you can:

- Describe a component by its provided and required interfaces.
- Define the interfaces, with operations and receptions.
- Nest components, and delegate a port to a part.
- Find an interface that something requires and nothing provides.

## Concepts

### Provided and required interfaces

```plantuml
component Storefront
component Ordering
interface OrderApi

Ordering -- OrderApi
Storefront --( OrderApi
```

`Ordering` **provides** `OrderApi`, so it implements the operations. UML draws a ball. `Storefront` **requires**
`OrderApi`, so it calls them. UML draws a socket. The two components meet at the interface, and neither depends on the
other. A second component that provides `OrderApi` could replace `Ordering`.

| Relationship | Ball and socket | Other notation |
| ------------ | --------------- | -------------- |
| Provided | `Ordering -- OrderApi` | `Ordering ..\|> OrderApi` |
| Required | `Storefront --( OrderApi` | `Storefront ..> OrderApi : <<use>>` |

### The contract

A component diagram shows the interfaces as small circles. A class diagram shows what is in them:

```plantuml
interface StockApi {
  + reserve(sku : String, quantity : Integer) : Boolean
}
interface OrderEvents {
  + <<signal>> OrderPlaced(orderNumber : String)
}
```

`reserve` is an **operation**. `OrderPlaced` is a **reception**, marked `<<signal>>`, which takes a signal. The sender of a
signal does not wait, and nothing comes back. UML lets a caller call an operation and wait, or call it and continue. This
course keeps one rule: a call to an operation waits, and everything that does not wait is a signal.

For events, the receiver provides the interface, because the receiver implements the reception. `Mailer` provides
`OrderEvents`, and `Ordering` requires it. The arrow of the dependency still goes from the sender to the contract.

### Inside a component

```plantuml
component Ordering {
  port orderPort
  component OrderService
  component OrderStore
  interface OrderRecords
}

orderPort -- OrderApi
orderPort --> OrderService : <<delegate>>
OrderService -- OrderApi
OrderStore -- OrderRecords
OrderService --( OrderRecords
```

A **port** is a named point on the boundary of a component. The outside sees the port and its interfaces. A **delegation**
passes the messages on to a part inside, which must provide the same interface. `OrderRecords` stays inside, so nothing
outside can use it.

### Component or class

A class is a unit of code. A component is a unit of design, with a boundary that a team agrees on. A component often
becomes a service, a library or an executable. In a class diagram, a component is a class with the keyword
`<<component>>`, so it can have attributes there. Module S4 uses both forms for the same element.

## Worked example

1. Draw [`examples/F5_shop.puml`](examples/F5_shop.puml).
2. List the interfaces:

   ```bash
   python tools/show.py interfaces part1-fundamentals/F5-components/examples/F5_shop.puml
   ```

   `Ordering` provides `OrderApi` through its port, and so does `OrderService` inside it.
3. Delete the line `StockService -- StockApi` and list the interfaces again. `StockApi` has no provider. Undo the change.

## Common mistakes

- Arrows between components with no interface. They say that something connects, but not what.
- A part inside that connects straight to a component outside. Use a port.
- The ball and the socket the wrong way round. The ball belongs to the component that does the work.
- One interface for everything that a component offers. Give each kind of client its own.

## Exercise

Open [`exercise/F5_exercise.puml`](exercise/F5_exercise.puml). Wire a search feature: a port, a delegation, an internal
interface and an event interface.

Run `python tools/check.py F5`. The starting file has 11 problems. The solution is in
[`solution/F5_solution.puml`](solution/F5_solution.puml).

## Further reading

- [PlantUML component diagrams](https://plantuml.com/component-diagram)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 11.6 (components)
