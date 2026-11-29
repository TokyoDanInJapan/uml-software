# S7: Deployment and variants

The deployment view says what runs where. This module adds artifacts and nodes, and shows how to draw one deployment
diagram for each configuration of ParcelHub. Rules check that each configuration is complete and that the software fits.
It walks through `PH06_Deployment.puml`.

## Learning objectives

After this module, you can:

- Package components in artifacts, and deploy the artifacts on nodes.
- Define types of node, with their resources.
- Model a decision that differs between deployments as a variation point.
- Draw a configuration, and check that it is complete.
- Check a memory budget.

## Logical and physical

Keep the two views apart. The logical architecture says what the components do. The deployment view says which hardware
and infrastructure exist, and what runs there. You can then change the hosting without changing the architecture.

## Artifacts

```plantuml
LockerFirmwareImage ..> LockerFirmware : <<manifest>>
BookingServiceImage ..> BookingService : <<manifest>>
```

The locker firmware is one image, so one artifact manifests it with all of its parts. Each cloud service is a container
image of its own.

## Types of node

```plantuml
class StandardBoard <<node>> <<embeddedBoard>> {
  .. embeddedBoard ..
  ramMiB = 512
  cpuCores = 4
  memoryBudgetMiB = 256
}
```

The firmware must leave half of the memory free for updates and logs, so the budget is 256 MiB. The tags come from the
profile.

Nodes have parts too:

```plantuml
PublicCluster *-- "nodes 3..*" ComputeNode
LockerUnit *-- "board 1" LockerBoard
LockerUnit *-- "locks 12..60" DoorLock
```

A cluster has at least three compute nodes, to leave room for the loss of one. The multiplicity records the intent. It does
not show that the replicas of a service run on different nodes, so it does not prove redundancy. A configuration draws one
node instance for the cluster and one for the locker unit. The `1..*` on the path to the cloud says that there are many
locker units.

## Variation points

Some decisions differ between deployments, such as the hosting. UML has no element for this, so ParcelHub uses an abstract
node type with the stereotype `<<variationPoint>>`. Each concrete subtype is an option:

```plantuml
abstract class CloudHosting <<node>> <<variationPoint>>
PublicCluster --|> CloudHosting
CampusServer --|> CloudHosting
```

ParcelHub has three variation points: `LockerBoard`, `CloudHosting` and `NetworkConnection`. The list of options is open.
A later file can add a subtype, as the exercise does. In SysML v2, a variation is a closed set.

## Configurations

Each configuration is a deployment diagram with instances:

```plantuml
mainframe deployment CityNetwork

node "lockerUnit : LockerUnit" as lockerUnit {
  node "board : StandardBoard" as board {
    artifact "locker-firmware.img" as LockerFirmwareImage
  }
  node "modem : LteModem" as modem
}
```

| Configuration | `LockerBoard` | `NetworkConnection` | `CloudHosting` |
| ------------- | ------------- | ------------------- | -------------- |
| `CityNetwork` | `StandardBoard` | `LteModem` | `PublicCluster` |
| `CampusNetwork` | `StandardBoard` | `EthernetAdapter` | `CampusServer` |

The diagrams show one representative locker unit. The heading of the frame names the configuration. Two diagrams with the
same heading show the same configuration, so a file can add to one without editing it.

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| An artifact manifests a component | A file with no purpose |
| Every component of the platform is in exactly one deployed artifact | A service that someone forgot to deploy, or deployed twice |
| A node has a concrete type | A configuration that has not decided |
| One option for each variation point | No connection, or two |
| Two diagrams of one configuration agree | An artifact on two nodes |
| The software fits the memory budget | A board that is too small |

The memory rule adds up `memoryFootprint` for every component that an artifact on the node manifests. A component with no
figure is an error, because unknown is not zero. So is a total that is not the sum of the parts. The firmware needs 240 MiB, against a
budget of 256 MiB.

## Worked example

1. Draw `PH06_CityNetwork` and `PH06_CampusNetwork` in
   [`PH06_Deployment.puml`](../parcelhub/model/PH06_Deployment.puml). What differs?
2. Delete the artifact `booking-service` from the city network. Run `python tools/check.py --course`, read the report and
   undo the change.
3. Change `memoryBudgetMiB` to 200. Both configurations fail. Undo the change.

## Common mistakes

- Components on nodes. Deploy artifacts.
- One diagram for all configurations, with notes about the differences.
- A configuration that leaves a variation point open.
- A resource figure with no source. Say in a comment whether it is an estimate or a measurement.

## Exercise

Some locker sites have no LTE coverage and no wired network. Open
[`exercise/S7_rural.puml`](exercise/S7_rural.puml) and complete the four TODOs:

1. Add the node type `SatelliteModem`.
2. Add the component `SatelliteModemDriver`, which needs 20 MiB, and its artifact.
3. Draw the configuration `RuralNetwork`, with the standard board. Run the check:

   ```text
   fail     RuralNetwork: the software on board needs 260 MiB, against a budget of 256 MiB.
   ```

4. The product team decides that rural lockers get a larger board. Add `LargeBoard`, and use it.

Run `python tools/check.py S7`. The starting file has 17 problems. The solution is in
[`solution/S7_rural.puml`](solution/S7_rural.puml).

## Further reading

- Part 1 module [F9](../../part1-fundamentals/F9-deployment-and-automation/README.md)
- Module [S4](../S4-logical-architecture/README.md), which defines the components
