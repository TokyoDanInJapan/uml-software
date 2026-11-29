# S4: Logical architecture: components and wiring

The logical architecture opens the black box. It shows the software components, how they compose into larger components,
and how they connect. It does not say where each component runs (module S7). This module walks through
`PH03_LogicalArchitecture.puml`.

## Learning objectives

After this module, you can:

- Define components with their values in class diagrams.
- Wire components through interfaces in component diagrams.
- Delegate the ports of a subsystem to its parts.
- Compute a property of the system from the values of its components.

## Two kinds of diagram

| Diagram | Shows | Question |
| ------- | ----- | -------- |
| Class diagram, `PH03_LockerComponents` | Attributes, tags and composition | What is each component, and what is it made of? |
| Component diagram, `PH03_LockerWiring` | Ports and interfaces | How do the components connect? |

Both show the same elements. `class AccessControl <<component>>` and `component AccessControl` are one component, because
the name is the same. Attributes fit in a class diagram, and wiring fits in a component diagram.

## Components

```plantuml
class AccessControl <<component>> <<firmware>> {
  processingTime : Seconds = 0.05
  memoryFootprint : MiB = 16
  .. firmware ..
  technology = "Rust"
  owningTeam = "Edge"
}
```

The attributes describe the running component. The tags describe the element in the model.

## Composition

```plantuml
LockerFirmware *-- "ui 1" TouchScreenUi
LockerFirmware *-- "accessControl 1" AccessControl
LockerFirmware *-- "codeCache 1" CodeCache
```

The locker firmware owns six components. Each role, such as `ui`, is a name that expressions can use.

## Wiring

```plantuml
component LockerFirmware <<firmware>> {
  port touchPort
  component TouchScreenUi <<firmware>>
  component AccessControl <<firmware>>
  interface CodeCheck
}

touchPort -- TouchInput
touchPort --> TouchScreenUi : <<delegate>>
TouchScreenUi -- TouchInput
AccessControl -- CodeCheck
TouchScreenUi --( CodeCheck
```

`TouchInput` is on the boundary, through a port. `CodeCheck` is internal, so nothing outside the firmware can use it. The
part behind a port must provide the interface that the port promises.

## Asynchronous events

The cloud services talk through events. The subscriber provides the interface, because it takes the event:

```plantuml
BookingService -- FleetEvents
LockerFleetService --( FleetEvents
AccessCodeService -- BookingEvents
BookingService --( BookingEvents
LockerFleetService -- CodeEvents
AccessCodeService --( CodeEvents
NotificationService -- PickupMessages
AccessCodeService --( PickupMessages
```

Read the chain from top to bottom. A locker reports a deposit, and the fleet service raises an event. The booking service
asks for a code. The access code service generates one. It sends the hash to the fleet service and the code itself to the
notification service. Two interfaces keep the two apart, so a new subscriber of `CodeEvents` never sees a code.

An event interface can have several providers. A publisher does not know how many subscribers it has.

## The design and the black box

```plantuml
ParcelHubPlatform --|> ParcelHubSystem
```

The design specialises the black box, so it inherits the properties. It redefines each one with an expression:

```plantuml
class ParcelHubPlatform <<component>> {
  /doorOpenLatency : Seconds = locker.unlockLatency
  /apiAvailability : Ratio = cloud.availability
}
class LockerFirmware <<component>> <<firmware>> {
  /unlockLatency : Seconds = ui.processingTime + accessControl.processingTime + compartmentManager.processingTime + doorDriver.actuationTime
}
```

The memory of the firmware is the sum over its parts:

```plantuml
{field} /memoryFootprint : MiB = parts.memoryFootprint->sum()
```

`parts` stands for the components that are parts, with or without a role, times their multiplicity. It is a shorthand of
this course. A part that someone adds later is in the sum. A part with no fixed number, such as `1..*`, is an error.

The slash says that the value follows from others. Each path follows roles to an attribute. UML lets you write such an
expression in any language. The course tools read a small part of OCL, and evaluate it.

| Property | Value |
| -------- | ----- |
| `doorOpenLatency` | 1.02 s |
| `notificationDelay` | 20.6 s |
| `apiAvailability` | about 0.9984 |

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| A component is part of a larger one | A component that nobody assembles |
| A component without parts has a kind | A component with no team |
| A required interface has a provider | A call that nobody answers |
| A provided interface has a user | Work that nobody needs |
| A port delegates to a part of its own component, with the same interface | A promise that nothing keeps |
| A design attribute has a value that can be computed, in its unit | A broken expression, or mixed units |

## Worked example

1. Draw `PH03_LockerWiring` and `PH03_CloudWiring` in
   [`PH03_LogicalArchitecture.puml`](../parcelhub/model/PH03_LogicalArchitecture.puml).
2. Follow a code from `touchPort` to the door driver. Which interfaces does it cross?
3. Change `codeCache` to `cache` in the composition of `LockerFirmware`, and run `python tools/check.py --course`. Two
   expressions break, and two claims can no longer be checked. Undo the change.

## Common mistakes

- Arrows between components without interfaces.
- A cycle of calls between services. Look for an event that breaks it.
- A value that someone added up by hand. Write the expression.
- Parts that reach past the boundary of their subsystem.

## Exercise

Security wants an audit log of every booking and of the issue of every code. The log keeps the hash, never the code. Each
event waits until the log has written it, so the log is a stage on the notification path. Open
[`exercise/S4_audit_log.puml`](exercise/S4_audit_log.puml) and complete the four TODOs. The audit log adds 0.05 s to the
notification path, so `notificationDelay` becomes 20.65 s. The check makes each stage slower in turn, and expects the
total to follow. SR-03 still holds.

Run `python tools/check.py S4`. The starting file has 7 problems. The solution is in
[`solution/S4_audit_log.puml`](solution/S4_audit_log.puml).

## Further reading

- Part 1 modules [F3](../../part1-fundamentals/F3-relationships/README.md) and
  [F5](../../part1-fundamentals/F5-components/README.md)
- Module [S5](../S5-interfaces-and-data/README.md), which defines the interfaces
