# ParcelHub case study model

ParcelHub is a network of smart parcel lockers. Courier companies book a compartment through an API. A courier puts the
parcel in the locker, and the recipient gets a pickup code by SMS. The recipient enters the code on the locker
touchscreen and the door opens.

ParcelHub is a software-based system. Most of its function is in software that runs in three places:

- **Locker firmware** on an embedded board in each locker. It runs the touchscreen, checks pickup codes and drives the
  door locks. It must work when the network is down.
- **Cloud services** in a container platform. They handle bookings, pickup codes, notifications and the connection to
  every locker.
- **An operator portal** in a web browser, for staff who monitor the network.

## Model files

Each file holds the diagrams of one view. Part 2 modules introduce the files in this order.

| File | View | Diagrams | Module |
| ---- | ---- | -------- | ------ |
| `model/PH00_Profile.puml` | Profile | Profile, data types | S1 |
| `model/PH01_Context.puml` | Context | Use case, class, component, sequence | S2 |
| `model/PH02_Requirements.puml` | Requirements | Class, with requirement stereotypes | S3 |
| `model/PH03_LogicalArchitecture.puml` | Logical architecture | Class, component | S4 |
| `model/PH04_Interfaces.puml` | Interfaces and data | Class | S5 |
| `model/PH05_Behaviour.puml` | Behaviour | Activity, state machine, sequence | S6 |
| `model/PH06_Deployment.puml` | Deployment | Deployment, class | S7 |
| `model/PH07_Verification.puml` | Verification | Class, with requirement stereotypes | S8 |

[`rules.py`](rules.py) holds the rules for each view, and
[`scripts/verify_design.py`](scripts/verify_design.py) checks the design values against the requirements.

## Check the model

```bash
python tools/check.py --course
python part2-software-design/parcelhub/scripts/verify_design.py part2-software-design/parcelhub/model/*.puml
```

The first command checks the case study and then every module.

## Key design values

| Requirement | Limit | Design value | How the model computes it |
| ----------- | ----- | ------------ | ------------------------- |
| SR-02 Code validity | at most 72 h | 72 h | `BookingService.codeValidity` |
| SR-03 Notification delay | at most 60 s | 20.6 s | Sum of the service processing times and the SMS dispatch delay |
| SR-04 Door open latency | at most 2 s | 1.02 s | UI + access control + compartment manager + door actuation |
| SR-05 Offline operation | at least 24 h | 72 h | `CodeCache.retention` |
| SR-06 API availability | at least 0.995 | about 0.9984 | Product of gateway, booking service and database availability |
| SR-07 No clear-text codes | true | true | Both code stores keep hashes only |

## What the model leaves out

The case study stays small enough to teach. A real design needs more:

- Duplicate and reordered reports. The events carry the time at which they happened, but no model says how to handle a report that arrives twice.
- The clock of a locker. A code expires offline by the clock of the locker, and no model limits the drift.
- Transport. The computed delays leave out MQTT, the event bus and retries. SR-03 applies while the locker is online.
- Proof of salted hashes. The design states that the stores keep only hashes. TC-07 inspects the salts.
- The audit log of module S4 delays each event until it is written. The model has the delay, and no acknowledgement message.

## Differences from the companion courses

The [SysML v2 course](https://github.com/TokyoDanInJapan/sysml-software) and the
[RDF course](https://github.com/TokyoDanInJapan/rdf-software) use the same scenario, the same requirements SR-01 to SR-07 and
the same design values. They differ in these points:

| Topic | UML | SysML v2 | RDF |
| ----- | --- | -------- | --- |
| Owner of the code validity | `BookingService` | `AccessCodeService` | Access code service |
| Internal interfaces | Every one, with operations | Ports and items, with some plain connections | Calls and events, without payloads |
| Operator portal | `OperatorConsole`, and `FleetMonitoring` on the fleet service | A plain connection to the cloud | Calls the API gateway |
| Courier code | A signal of its own | The same message as a pickup code | The same message as a pickup code |
| Rural lockers (S7) | A larger board | Stops at the constraint that fails | A larger board |
| Memory budget | Checked against half of the memory | 256 MiB as a number | Checked against half of the memory |
| Test runs | TC-05 has not run | No results recorded | All runs passed |
| Capstone alerts | The notification service | A cold chain service | A cold chain service |

The test runs are examples. Nobody ran these tests.
