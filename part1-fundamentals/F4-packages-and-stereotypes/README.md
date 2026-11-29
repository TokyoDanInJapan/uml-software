# F4: Packages, stereotypes, profiles and constraints

UML is general, and your system is specific. This module shows how to group a model with packages, how to add the words
of your own domain with stereotypes, and how to write rules that a picture cannot show.

## Learning objectives

After this module, you can:

- Group elements in packages and show the dependencies between packages.
- Find a dependency cycle and remove it.
- Use stereotypes and tags to classify elements.
- Define a profile, so that everyone uses the same stereotypes.
- Write a constraint as an OCL invariant.

## Concepts

### Packages

A package is a namespace that groups elements. A dependency between packages says that something in one needs something
in the other:

```plantuml
package Web {
  class OrderController <<controller>>
}
package Domain {
  class Order <<aggregateRoot>>
}

Web ..> Domain : <<import>>
```

Keep the dependencies free of cycles. Two packages in a cycle cannot change, build or be tested apart. To break a cycle,
move the shared part to a third package, or let the lower package define an interface that the higher one realises.

### Stereotypes and tags

A **stereotype** adds a meaning to a kind of UML element. Write it in guillemets, as `<<controller>>`. A stereotype can
have **tags**, which are values that each marked element must give:

```plantuml
class Order <<aggregateRoot>> {
  total : Integer
  .. aggregateRoot ..
  owningTeam = "Orders"
}
```

The tags stand in a compartment with the name of the stereotype. They describe the model element. An attribute describes
the objects. Every order has a total, but only the class `Order` has an owning team.

### Profiles

A **profile** is a set of stereotypes. It is a model, so you can draw it:

```plantuml
class Class <<metaclass>>
class aggregateRoot <<stereotype>> {
  owningTeam : String
}

aggregateRoot --> Class : <<extension>>
```

`Class` is a **metaclass**, which is an element of UML itself. The extension says that `<<aggregateRoot>>` applies to
classes. UML draws an extension as a line with a filled arrowhead. PlantUML has no such line, so this programme uses `-->`
with a keyword.

A profile has an effect only where you **apply** it. A package that applies a profile can use its stereotypes. UML draws
a dashed arrow with the keyword `<<apply>>` from the package to the profile. PlantUML has no profile element and no
application, so this course uses a convention. A profile is a diagram of `<<stereotype>>` classes, and it applies to the
whole model. A full UML tool asks for both.

Without a profile, `<<agregateRoot>>` is as good as `<<aggregateRoot>>`. With one, a tool can report the misspelt word.

Module S1 uses a profile to add requirements to UML. The stereotypes `<<deriveReqt>>`, `<<satisfy>>` and `<<verify>>`
have the names that SysML v1 gave them, and SysML v1 is itself a UML profile.

### Constraints

A constraint is a condition that must hold. Write it in curly brackets. The Object Constraint Language (OCL) is the
language that the OMG defines for constraints:

```text
context Order inv paidInFull:
paid <= total
```

`context` names the class, `inv` says that the condition always holds, and the rest is the condition. Other useful forms
are `pre` and `post`, for the condition before and after an operation. Put a short constraint in a note beside its class.

Plain language in curly brackets is also a valid constraint. Use OCL when you want a tool to check it.

## Worked example

Open [`examples/F4_shop.puml`](examples/F4_shop.puml).

1. Which packages does `Domain` depend on? Why does that make it easy to test?
2. Find the tag of `Order`, and its definition in the profile.
3. Read the constraint in the note. Write a second one: the total is never negative.

## Common mistakes

- A stereotype that repeats the kind of element, such as `<<class>>`.
- A stereotype that nobody defined. Draw the profile.
- A tag for something that differs between objects. Use an attribute.
- Packages that follow the org chart. Follow the dependencies.

## Exercise

Open [`exercise/F4_exercise.puml`](exercise/F4_exercise.puml). Add two stereotypes to the profile, use them, and remove
the dependency cycle between the packages.

Run `python tools/check.py F4`. The starting file has 7 problems. The solution is in
[`solution/F4_solution.puml`](solution/F4_solution.puml).

## Further reading

- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 12 (packages and profiles)
- [OCL 2.4](https://www.omg.org/spec/OCL/2.4/)
