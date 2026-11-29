# S6: Behaviour: workflows, interactions and lifecycles

ParcelHub uses three kinds of behaviour diagram. An activity describes a workflow, a sequence diagram describes one
interaction, and a state machine describes a lifecycle. This module shows how to choose between them, how to link each one
to its owner, and how rules find the gaps. It walks through `PH05_Behaviour.puml`.

## Learning objectives

After this module, you can:

- Choose an activity, a sequence diagram or a state machine for a behaviour.
- Refine a use case into an activity with partitions.
- Show that a workflow runs without the cloud.
- Keep messages consistent with the interfaces, and triggers consistent with the signals.
- Find gaps in a state machine.

## Which diagram

| Question | Activity | Sequence | State machine |
| -------- | -------- | -------- | ------------- |
| What does it follow? | The steps | The messages of one scenario | The events in a life |
| Best for | Order, decisions, parallel work | Who calls whom | What is allowed when |
| ParcelHub example | Collect a parcel | Notify after a deposit | A compartment |

## The owner

UML says that a behaviour belongs to a classifier. The heading of the frame names it:

```plantuml
mainframe stm CompartmentController::CompartmentLifecycle
```

Every compartment controller has its own compartment lifecycle. The rules use the owner, so the heading is required for
activities and state machines.

## Workflows

```plantuml
mainframe act LockerFirmware::CollectParcelFlow
|TouchScreenUi|
start
:Read the code;
|AccessControl|
:Hash the code;
|CodeCache|
:Look up the hash;
|AccessControl|
if (Is the code valid?) then (no)
  |TouchScreenUi|
  :Show "Code not recognised. Please try again.";
else (yes)
  |CompartmentManager|
  :Request the unlock;
  ...
```

Each partition is a component. A rule checks that every partition is the owner or part of it, and it allows no actor. The owner here is the locker
firmware, so no step can run in the cloud. The diagram is evidence for SR-05, which says that a locker works offline.

`PH05_DepositParcelFlow` has a fork. After the door closes, the locker queues an event and updates the screen, in either
order.

## Interactions

`PH05_CollectParcel` shows the same scenario as messages:

```plantuml
Recipient ->> ui : CodeEntered(code)
ui -> accessControl : checkCode(code)
accessControl -> codeCache : lookUpHash(codeHash)
codeCache --> accessControl : result
accessControl --> ui : result
```

For each message, the rules ask three things:

1. Does the receiver provide an interface with this operation or reception?
2. Does the sender require that interface?
3. Is the arrow right? A call is `->`, and a signal is `->>`.

`PH05_DepositNotification` shows the path that SR-03 limits to 60 seconds. Its lifelines are the terms of the sum for
`notificationDelay` in module S4.

## Lifecycles

```plantuml
[*] --> Available
Available --> Reserved : ReserveCompartment
Available --> OutOfService : FaultDetected
Reserved --> Depositing : CourierAuthenticated / send UnlockCommand
Reserved --> Available : after(24 h)
Depositing --> Occupied : DoorClosed / send EventReported
```

`PH05_ParcelLifecycle` has the trigger `after(codeValidity)`. The duration is an attribute of the owner, `BookingService`,
and SR-02 limits the same attribute. With `after(72 h)`, the lifecycle and the requirement could drift apart, so
a rule requires the attribute.

Each other trigger is a signal of the model. It is a reception of an interface in `PH04_Interfaces.puml`, or an internal signal.
A signal after `send` must exist too.

An expired parcel still accepts `ParcelCollected`. A locker that was offline reports a collection late, and the cloud may
have expired the parcel in between.

`PH05_LockerOperatingMode` has two regions. A locker can be offline and in maintenance at the same time, so connectivity
and service mode are independent.

## Rules for this view

| Rule | Finds |
| ---- | ----- |
| A partition is part of the owner | A step that runs in the wrong place |
| A decision labels its branches | A branch that a reader must guess |
| The receiver provides the message, and the sender requires it | A call that the architecture cannot carry |
| The arrow matches the operation | A sender that waits for a signal |
| One initial transition, every state reachable, no dead ends | A broken lifecycle |
| No two transitions that can fire together | An ambiguous lifecycle |
| A duration expression can be evaluated for the owner | A timeout that nothing defines |
| A duration in hours of the owner is one of its timeouts | A limit that the behaviour ignores |
| A trigger is a signal | An event that nobody can send |

## From model to code

A state machine maps directly to code. The states become an enumeration, the signals become message types, and the
transitions become a function from a state and an event to a state. Write the transition table as a test:

```bash
python tools/show.py transitions part2-software-design/parcelhub/model/PH05_Behaviour.puml
```

## Worked example

1. Draw the eight diagrams of [`PH05_Behaviour.puml`](../parcelhub/model/PH05_Behaviour.puml).
2. In `PH05_CollectParcelFlow`, change the partition of "Look up the hash" to `BookingService`. Run
   `python tools/check.py --course`. The rule says that the step runs outside the locker firmware. Undo the change.
3. In `PH05_CollectParcel`, change `ui -> accessControl` to `ui ->> accessControl`. Read the report and undo the change.
4. A compartment is `Occupied` and the door driver raises `FaultDetected`. What happens? Is that what you want?

## Common mistakes

- One activity for the whole system. Give each owner its own.
- A state named after an action, such as `SendingNotification`.
- A message whose name is a description. Use the operation.
- A sequence diagram for every path. Draw the ones that answer a question.

## Exercise

Open [`exercise/S6_behaviour.puml`](exercise/S6_behaviour.puml) and complete the three TODOs:

1. Add the signals `DoorJammed` and `ReminderDue`. Remove the placeholder class.
2. A door can jam. Copy the compartment lifecycle and add transitions from `Depositing` and `Collecting` to `OutOfService`.
3. Recipients forget parcels. Copy the parcel lifecycle and add a reminder after 48 hours. The two timeouts follow
   `reminderDelay` and `codeValidity`, so they still add up when someone changes one. The check changes `codeValidity` to
   prove it.

Run `python tools/check.py S6`. The starting file has 13 problems. The solution is in
[`solution/S6_behaviour.puml`](solution/S6_behaviour.puml).

## Further reading

- Part 1 modules [F6](../../part1-fundamentals/F6-use-cases-and-activities/README.md),
  [F7](../../part1-fundamentals/F7-sequences/README.md) and [F8](../../part1-fundamentals/F8-state-machines/README.md)
