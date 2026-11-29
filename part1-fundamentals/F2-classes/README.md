# F2: Classes, data types, enumerations and objects

A class describes a kind of thing: its data, its behaviour and the rules that hold for it. This module shows how to write
attributes and operations, when to use a data type or an enumeration, and how an object diagram checks a class diagram.

## Learning objectives

After this module, you can:

- Write attributes with visibility, type, multiplicity and a default value.
- Write operations with parameters and a return type.
- Choose between a class, a data type and an enumeration.
- Mark derived attributes, static features and abstract classes.
- Draw an object diagram as an example of a class diagram.

## Concepts

### Attributes

```plantuml
class Product {
  + sku : String
  - stockLevel : Integer = 0
  + keywords : String [0..*]
  /available : Boolean = stockLevel > 0
}
```

An attribute has up to six parts:

| Part | Example | Meaning |
| ---- | ------- | ------- |
| Visibility | `+` public, `-` private, `#` protected, `~` package | Who can see it |
| Derived | `/` | The value follows from other values |
| Name | `stockLevel` | |
| Type | `: Integer` | A primitive type, or a type of the model |
| Multiplicity | `[0..*]` | How many values. Without it, exactly one |
| Default | `= 0` | The value of a new object |

PlantUML draws visibility as coloured icons by default. `skinparam classAttributeIconSize 0` makes it draw the signs of UML.

UML has five primitive types: `Boolean`, `Integer`, `Real`, `String` and `UnlimitedNatural`. Define every other type in
the model.

### Operations

```plantuml
class Product {
  + reserve(quantity : Integer) : Boolean
  {static} + findBySku(sku : String) : Product
}
```

An operation says what can be asked of an object. It does not say how the object does it. `{static}` marks a feature of
the class itself, which is drawn underlined. `{abstract}` marks an operation with no implementation, which is drawn in
italics.

PlantUML treats a line with brackets as an operation. Write `{field}` in front of an attribute whose default value has
brackets.

### Class, data type or enumeration

| Kind | Use it when | Example |
| ---- | ----------- | ------- |
| `class` | Two things with the same values can still be different things | `Order`, `Customer` |
| `class X <<dataType>>` | Two values that are equal are the same value | `Money`, `Address` |
| `enum` | The values are a short list that you know in advance | `OrderStatus` |

Two orders with the same total are two orders. Two amounts of 8.50 pounds are the same amount. In code, a data type is
often an immutable value object or a record.

### Objects

An object diagram shows individuals at one moment:

```plantuml
object "mug : Product" as mug {
  sku = "MUG-01"
  stockLevel = 12
}
```

The label has the form `name : Type`. An object diagram is a test of a class diagram. If you cannot draw a real example,
the classes are wrong.

### How much detail

Model what the design depends on. Getters, setters and framework classes add lines and no information. Leave them to the
code.

## Worked example

Open [`examples/F2_catalogue.puml`](examples/F2_catalogue.puml).

1. Find the private attribute, the derived attribute and the static operation of `Product`.
2. Say why `Money` is a data type and `Product` is a class.
3. Look at `F2_Snapshot`. Check each value against the type of its attribute.
4. Add a second object of type `Product` with a stock level of 0. What is the value of `available`?

## Common mistakes

- An attribute whose type is another class, such as `customer : Customer`, where readers need to see the link. UML allows
  the attribute. This course draws an association instead (module F3), because a line is easier to see.
- A `String` for a value from a short list. Use an enumeration.
- A derived attribute without `/`. A reader then thinks that someone must set it.
- Every field of the database table in the class. Model what the design depends on.

## Exercise

Open [`exercise/F2_exercise.puml`](exercise/F2_exercise.puml). It models the orders of a web shop. Complete the five
TODOs: attributes, a derived attribute, operations, an enumeration and a data type.

Run `python tools/check.py F2`. The starting file has 8 problems. The solution is in
[`solution/F2_solution.puml`](solution/F2_solution.puml).

## Further reading

- [PlantUML class diagrams](https://plantuml.com/class-diagram)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 9 (classification) and clause 10 (simple classifiers)
