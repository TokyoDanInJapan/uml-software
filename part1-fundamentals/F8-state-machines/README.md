# F8: State machines

A state machine describes how one thing reacts to events over its life. Orders, sessions, connections and jobs all have
one, whether or not anyone draws it. This module shows the notation, and the gaps that a check can find.

## Learning objectives

After this module, you can:

- Draw states and transitions with triggers, guards and effects.
- Use time events and change events.
- Use entry, do and exit behaviour.
- Use composite states and parallel regions.
- Find unreachable states, dead ends and ambiguous transitions.

## Concepts

### States and transitions

```plantuml
state LoggedOut
state Active
state Locked

[*] --> LoggedOut
LoggedOut --> Active : LoginSucceeded
LoggedOut --> LoggedOut : LoginFailed [failures < 5] / failures = failures + 1
LoggedOut --> Locked : LoginFailed [failures >= 5]
Active --> LoggedOut : after(15 min)
```

A **state** is a condition that lasts, such as `Active`. A **transition** has up to three parts, written
`trigger [guard] / effect`:

| Part | Example | Meaning |
| ---- | ------- | ------- |
| Trigger | `LoginFailed` | The event that starts it |
| Guard | `[failures < 5]` | The transition fires only if this is true |
| Effect | `/ failures = failures + 1` | What happens on the way |

`[*]` is the initial pseudostate at the start of an arrow, and the final state at the end of one.

### Triggers

| Trigger | Example | Fires |
| ------- | ------- | ----- |
| Signal or call | `Logout` | When the event arrives |
| Time | `after(15 min)` | A fixed time after the state is entered |
| Change | `when(errorRate > 0.05)` | When the condition becomes true |

A transition with no trigger is a **completion transition**. It fires when the work of the state is done: its entry and
`do` behaviour have ended, and its regions have reached their final states. A state with no such work completes at once.
`Succeeded --> [*]` leaves `Succeeded` as soon as it is entered.

An event that arrives in a state with no transition for it is lost. Ask about every event in every state.

### Behaviour in a state

```plantuml
Active : entry / start the idle timer
Active : do / refresh the token
Active : exit / stop the idle timer
```

`entry` runs each time that the state is entered, whichever transition led there. `exit` runs each time that it is left.
`do` runs while the state lasts.

### Composite states and regions

```plantuml
state Running {
  state Healthy
  state Degraded
  [*] --> Healthy
  Healthy --> Degraded : when(errorRate > 0.05)
  --
  state Normal
  state ScaledOut
  [*] --> Normal
  Normal --> ScaledOut : LoadRose
}
```

A **composite state** contains states. A transition from `Running` leaves whichever states are active inside. The line
`--` separates two **regions**, which are active at the same time. An instance is then, for example, `Degraded` and
`ScaledOut`. Without regions, the number of states doubles with each new concern.

### What a check can find

| Problem | Meaning |
| ------- | ------- |
| No initial transition | Nobody knows where the machine starts |
| Unreachable state | No path of transitions leads to it |
| Dead end | The state has no way out, and is not final |
| Ambiguous transitions | Two transitions from one state have the same trigger, and one has no guard or both have the same one |

UML allows a dead end, and does not say which of two ambiguous transitions fires. This course reports both, because each
one is usually a mistake. The check cannot tell whether two different guards overlap.

### Activity or state machine

| Question | Activity | State machine |
| -------- | -------- | ------------- |
| What drives it? | It runs from start to end | Events arrive in any order |
| How long does it last? | One request or one job | The life of an object |
| What matters? | The order of the steps | What is allowed in each state |

## Worked example

Open [`examples/F8_states.puml`](examples/F8_states.puml) and print the transition tables:

```bash
python tools/show.py transitions part1-fundamentals/F8-state-machines/examples/F8_states.puml
```

```text
== F8_LoginSession
from       trigger         guard          effect                   to
[*]                                                                LoggedOut
LoggedOut  LoginSucceeded                                          Active
LoggedOut  LoginFailed     failures < 5   failures = failures + 1  LoggedOut
LoggedOut  LoginFailed     failures >= 5                           Locked
Active     Logout                                                  LoggedOut
Active     after(15 min)                                           LoggedOut
Locked     after(1 h)                                              LoggedOut
```

1. Trace two failed logins, a successful login and a timeout through the table.
2. `failures` never returns to 0. Add an effect that resets it, on the right transition.
3. What does `Terminate` do when the instance is `Degraded` and `ScaledOut`?

## Common mistakes

- States named after actions, such as `SendingEmail`. A state is a condition that lasts.
- A state machine for steps that always run in the same order. Use an activity.
- Two transitions with the same trigger and no guards.
- Guards that leave a gap, such as `[n < 5]` and `[n > 5]`.

## Exercise

Open [`exercise/F8_exercise.puml`](exercise/F8_exercise.puml). Complete the lifecycle of a background job, with a timeout
and a counter that limits the number of retries.

Run `python tools/check.py F8`. The starting file has 25 problems, because the states are not connected. The solution is
in [`solution/F8_solution.puml`](solution/F8_solution.puml).

## Further reading

- [PlantUML state diagrams](https://plantuml.com/state-diagram)
- [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/), clause 14 (state machines)
