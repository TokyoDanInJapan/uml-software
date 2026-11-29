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

## Differences from the companion courses

The [SysML v2 course](https://github.com/TokyoDanInJapan/sysml-software) and the
[RDF course](https://github.com/TokyoDanInJapan/rdf-software) use the same values. The UML model differs in three places:

- `BookingService` holds the code validity, because its parcel lifecycle uses it as a timeout.
- The notification service gets the code in `PickupCodeReady`. No service stores it, so the Recipient API returns the state
  of a parcel and no code.
- Events between services use an event bus. Only calls inside the firmware are in-process.
