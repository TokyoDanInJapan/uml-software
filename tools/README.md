# The course tools

| File | Purpose |
| ---- | ------- |
| `check.py` | Checks a module, or the whole course |
| `show.py` | Prints what a model says, as text |
| `umlmodel.py` | Reads PlantUML files into one model |
| `evaluate.py` | Evaluates derived attributes and constraints, and checks their units |
| `compare.py` | Compares answers whatever their spelling, such as `after(600 s)` and `after(10 min)` |
| `selftest.py` | Tests the tools with planted mistakes |

The rules of the case study are in [`../part2-software-design/parcelhub/rules.py`](../part2-software-design/parcelhub/rules.py).

## The syntax that the tools read

The tools read a subset of PlantUML. A line outside the subset is a syntax error, even if PlantUML can draw it.

| Diagram | Elements | Lines |
| ------- | -------- | ----- |
| Any | `@startuml Name`, `@enduml`, `'` comments, `title`, `mainframe`, `hide`, `show`, `skinparam`, notes, legends | |
| Structure | `class`, `abstract class`, `interface`, `enum`, `object`, `actor`, `usecase`, `component`, `node`, `artifact`, `database`, `package`, `rectangle`, `port`, `portin`, `portout`, `cloud`, `folder` | `--` `-->` `*--` `o--` `--\|>` `..\|>` `..>` `--(` and their mirror images |
| Sequence | `participant`, `actor`, `boundary`, `control`, `entity`, `database`, `queue`, `alt`, `opt`, `loop`, `par`, `break`, `critical`, `group` | `->` `->>` `-->` `-->>` |
| State | `state`, regions with `--`, `entry`, `do` and `exit` | `-->` |
| Activity | `start`, `stop`, `end`, `:action;`, `if`, `elseif`, `else`, `while`, `fork`, `\|partition\|` | |

Five rules are stricter than PlantUML:

- Every diagram has a name.
- Declare an element in each diagram that shows it. PlantUML creates a new class for an unknown name.
- Put spaces around an arrow, and name elements with letters, digits and underscores.
- An element has one operation for each name. UML allows overloading, and the course does not use it.
- Declare every participant and every state. A sequence diagram has at least one `participant`.

A class with a keyword in guillemets is an element of that kind: `class X <<component>>`, `<<node>>`, `<<artifact>>`,
`<<actor>>`, `<<signal>>`, `<<dataType>>`, `<<metaclass>>` or `<<stereotype>>`.
