# S5: Interfaces, APIs and data

Teams depend on each other through interfaces, so the interfaces deserve the most precise part of the model. This module
shows how to write operations, receptions and data types, how to record the protocol, and how to version an API. It walks
through `PH04_Interfaces.puml`.

## Learning objectives

After this module, you can:

- Define an interface with operations and receptions.
- Define the messages as data types and enumerations.
- Record the protocol of an interface with a stereotype.
- Add a version to an API without breaking its clients.
- Map an interface to OpenAPI or AsyncAPI.

## Calls and signals

```plantuml
interface CarrierApi <<https>> {
  + bookCompartment(request : BookingRequest) : BookingResponse
  .. https ..
  version = "REST over HTTP/2"
}
interface LockerUplink <<mqtt>> {
  + <<signal>> DepositEvent(bookingId : String, compartmentNumber : Integer, depositedAt : DateTime)
  + <<signal>> Heartbeat(lockerId : String, firmwareVersion : String)
  .. mqtt ..
  version = "5.0"
}
```

| | Operation | Reception |
| - | --------- | --------- |
| Notation | `bookCompartment(...) : BookingResponse` | `<<signal>> DepositEvent(...)` |
| The sender, in this course | Waits | Continues |
| Result | Can return a value | Returns nothing |
| Arrow in a sequence diagram | `->` | `->>` |
| ParcelHub example | Carrier API over HTTPS | Locker link over MQTT |

UML also allows an asynchronous call to an operation. The course leaves it out, so that one look at the interface tells you
whether the sender waits.

The locker link is two interfaces, because messages travel in both directions. The cloud provides `LockerUplink`, and the
locker provides `LockerDownlink`.

## Data types

```plantuml
class BookingRequest <<dataType>> {
  parcelId : String
  size : CompartmentSize
  recipientPhone : String
  preferredLockerId : String [0..1]
}
class BookingResponse <<dataType>> {
  bookingId : String
  accepted : Boolean
  lockerId : String [0..1]
  compartmentNumber : Integer [0..1]
}
```

`[0..1]` says that a field is optional. A rejected booking has no locker. Model the fields that the design depends on. The
full schema stays with the code.

An event carries the time at which it happened, such as `depositedAt`. A locker can be offline, so the time of arrival says
little. `CodeIssued` carries `expiresAt`, so a locker can expire a code without the cloud.

Some messages carry security decisions. `CodeIssued` carries a hash, so the cloud never sends a code to a locker in clear
text. In the cloud, only `PickupCodeReady` carries the code, on its way to the recipient. At the locker, the recipient
types the code, and access control hashes it at once. SR-07 forbids storing the code, so no service can look it up later. For this reason, `ParcelInfo` has the state of a parcel and no code.

## Protocols

The stereotype of an interface names its protocol, and the tag `version` says which one. `<<inProcess>>` marks a call
inside one process, `<<eventBus>>` an event between services, and `<<gpio>>` a hardware signal. A script can read the stereotypes to list, for example, everything
that crosses a network.

## Versions

```plantuml
CarrierApiV2 --|> CarrierApi
```

An interface that specialises another one inherits its operations. A component that provides `CarrierApiV2` also provides
`CarrierApi`, so existing clients still work. A change that removes or renames something needs a new interface with no
generalisation. Keep both while the clients migrate.

## From the model to API specifications

| UML | OpenAPI | AsyncAPI |
| --- | ------- | -------- |
| Interface | API or tag | Channel group |
| Operation | Path and method | |
| Parameter type | Request schema | |
| Return type | Response schema | |
| Reception | | Operation on a channel |
| Data type | Schema | Message payload |
| Protocol stereotype | Server URL scheme | Server protocol |

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| An interface has an operation or a reception | An empty contract |
| An interface has one protocol | A contract that nobody can implement |
| Each parameter and return type exists | A message with no definition |
| A reception returns nothing | A sender that waits for a signal |
| A data type is used | A leftover |

## Worked example

1. Draw `PH04_LockerLink` in [`PH04_Interfaces.puml`](../parcelhub/model/PH04_Interfaces.puml). For each reception, find
   who sends it.
2. Print who provides and requires each interface:

   ```bash
   python tools/show.py interfaces part2-software-design/parcelhub/model/PH0[134]*.puml
   ```

3. Change the type of the parameter of `bookCompartment` to `BookingOrder`. Run `python tools/check.py --course`, read
   the report and undo the change.

## Common mistakes

- An operation for an event, such as `depositEvent() : Boolean`. The sender would have to wait.
- `String` for everything. Use data types and enumerations.
- One interface with every operation of a service.
- A copy of the whole database schema.

## Exercise

Version 2 of the Carrier API adds cancellation, for the use case that you added in module S2. Open
[`exercise/S5_cancellation.puml`](exercise/S5_cancellation.puml) and complete the four TODOs: two data types, the new
interface, its operation and the wiring.

Run `python tools/check.py S5`. The starting file has 7 problems. The solution is in
[`solution/S5_cancellation.puml`](solution/S5_cancellation.puml).

## Further reading

- Part 1 modules [F2](../../part1-fundamentals/F2-classes/README.md) and
  [F5](../../part1-fundamentals/F5-components/README.md)
- [OpenAPI](https://spec.openapis.org/oas/latest.html) and [AsyncAPI](https://www.asyncapi.com/docs)
