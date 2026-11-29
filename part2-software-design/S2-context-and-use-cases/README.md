# S2: System context, stakeholders and use cases

The context view treats the system as a black box. It names the people and the external systems that interact with it, the
interfaces at its boundary and the use cases that it supports. Model the context first, because every later view refers
to it. This module walks through `PH01_Context.puml`.

## Learning objectives

After this module, you can:

- Draw a use case diagram for a whole system.
- Describe the system of interest as a black box, with measurable properties.
- Draw the context as a component diagram, with the interfaces at the boundary.
- Write the steps of a use case as a system sequence diagram.

## Use cases

`PH01_UseCases` has five actors and six use cases. `AuthenticateRecipient` has no actor of its own, because
`CollectParcel` includes it.

| Use case | Primary actor | Result when it succeeds |
| -------- | ------------- | ----------------------- |
| `BookCompartment` | Carrier system | A compartment of the right size is reserved for the parcel |
| `DeliverParcel` | Courier | The parcel is locked in, and the recipient has a pickup code |
| `AuthenticateRecipient` | Recipient | The right of the recipient to the parcel is proved |
| `CollectParcel` | Recipient | The recipient has the parcel, and the compartment is free |
| `ReturnExpiredParcel` | Courier | A parcel that nobody collected is out of the locker |
| `MonitorLockerNetwork` | Operator | Faulty compartments are out of service |

Write the result as a state of the world. "Reserve a compartment" is an action, and a test cannot check it.

## The boundary

Decide what is inside. ParcelHub does not build a recipient app. Courier companies embed the Recipient API in their own
tracking apps. The app is outside the boundary, and the API is an external interface.

## The black box

```plantuml
class ParcelHubSystem <<component>> <<systemOfInterest>> {
  doorOpenLatency : Seconds
  notificationDelay : Seconds
  codeValidity : Hours
  offlineAutonomy : Hours
  apiAvailability : Ratio
  codesStoredInClear : Boolean
}
```

The black box declares the properties that the requirements constrain. It gives them no values. The design (module S4)
does. A requirement such as "unlock within 2 seconds" then does not depend on any one design.

## The context diagram

`PH01_SystemContext` connects the actors to the black box through interfaces:

```plantuml
ParcelHubSystem -- CarrierApi
CarrierSystem --( CarrierApi

MessagingGateway -- Messaging
ParcelHubSystem --( Messaging
```

ParcelHub provides the Carrier API, and the carrier system requires it. The messaging gateway provides `Messaging`, and
ParcelHub requires it. The balls and the sockets show who depends on whom. Module S5 defines what is in each interface.

## System sequence diagrams

A system sequence diagram shows one use case, with the system as a single lifeline:

```plantuml
actor Recipient
participant ": ParcelHubSystem" as hub

Recipient ->> hub : CodeEntered
alt the code is valid
  hub --> Recipient : compartment open
else the code is not valid
  hub --> Recipient : try again
end
```

`: ParcelHubSystem` is an individual with no name of its own. The message `CodeEntered` is a reception of `TouchInput`,
which ParcelHub provides. Module S6 opens the box and shows what happens inside.

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| A use case has an actor, or is included | A use case that nobody wants |
| An actor takes part in a use case | An actor with no purpose |
| An actor uses or provides an interface | An actor that cannot reach the system |
| A use case is inside its subject | A use case outside the boundary |
| One system of interest | Two black boxes |

## Worked example

1. Draw the five diagrams of [`PH01_Context.puml`](../parcelhub/model/PH01_Context.puml).
2. For each interface in `PH01_SystemContext`, say who provides it and who requires it. Compare your answers with the tool:

   ```bash
   python tools/show.py interfaces part2-software-design/parcelhub/model/PH01_Context.puml
   ```

3. Delete the line `Courier -- ReturnExpiredParcel`, and run `python tools/check.py --course`. Read the report, then undo
   the change.

## Common mistakes

- Components in the context view. If a name is a technology, it belongs in the design.
- Use cases that describe screens, such as "Press OK".
- No actors for external systems. The messaging gateway is an actor too.
- Values for the properties of the black box.

## Exercise

ParcelHub has two new requests. Open [`exercise/S2_context.puml`](exercise/S2_context.puml), which adds to the case study
without editing it, and complete the four TODOs:

1. Connect the carrier system to the use case `CancelBooking`.
2. Add the actor `BuildingManager` and the use case `ViewLockerStatus`.
3. Add the external interface `BuildingPortal`.
4. Define the interface in a class diagram of its own.

`python tools/check.py S2` reads your file together with the views that [`checks/include.txt`](checks/include.txt) names,
and applies their rules. The starting file has 7 problems. The solution is in
[`solution/S2_context.puml`](solution/S2_context.puml).

## Further reading

- Part 1 modules [F5](../../part1-fundamentals/F5-components/README.md) and
  [F6](../../part1-fundamentals/F6-use-cases-and-activities/README.md)
- Module [S3](../S3-requirements/README.md), which turns the use cases into requirements
