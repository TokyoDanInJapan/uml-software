# F0: Set up the tools and check your first model

This module installs the tools that the programme uses and checks that they work. At the end, you can check a UML model
from the command line, draw it, and get the same check on every pull request in your own fork. Complete it before module
F1. It takes about 30 minutes.

## Learning objectives

After this module, you can:

- Run `python tools/check.py` on a module and read its report.
- Draw a diagram with PlantUML.
- Tell a syntax error from a problem in the model.
- Keep your exercise work on a branch in your own fork, and open a pull request for it.

## What you need

| Tool | Purpose | Notes |
| ---- | ------- | ----- |
| Git | Version control of the course and your exercises | Any recent version |
| GitHub account | Holds your fork of the course | A free account is enough |
| Python | Runs the course checker | 3.12 or later. No packages to install |
| Java, Graphviz and PlantUML | Draw the diagrams | Optional for the checks |
| A text editor | Edits PlantUML files | Any editor. VS Code has a preview extension |

Every tool is free and open source. Nothing needs a licence key.

## Step 1: Get the course

1. Open [the course repository](https://github.com/TokyoDanInJapan/uml-software) on GitHub and select **Fork**. GitHub
   creates a copy of the course under your account.
2. Clone your fork and create a branch for your work:

   ```bash
   git clone https://github.com/<your-github-name>/uml-software.git
   cd uml-software
   git switch -c exercises/<your-name>
   ```

Keep all your exercise changes on this branch. The `main` branch then stays a clean copy of the course.

## Step 2: Install the drawing tools

Install Java, Graphviz and PlantUML with your package manager:

| System | Command |
| ------ | ------- |
| Arch Linux | `sudo pacman -S plantuml graphviz` |
| macOS with Homebrew | `brew install plantuml graphviz` |
| Any other system | Install Java and Graphviz, then download the JAR file from the [PlantUML site](https://plantuml.com/download) |

Some Linux distributions ship an old PlantUML that cannot draw ports. If a diagram with ports fails, use the JAR file.

If you use VS Code, install the **PlantUML** extension (`jebbs.plantuml`). It shows the diagram next to the text. Open a
`.puml` file, put the cursor in a diagram and press Alt+D.

CAUTION: Do not send confidential diagrams to a public PlantUML server. The server receives the full text of each
diagram. Keep the rendering on your machine.

## Step 3: Check your first model

Open [`examples/F0_first_model.puml`](examples/F0_first_model.puml):

```plantuml
@startuml F0_FirstModel
class Greeter {
  greeting : String = "Hello, UML"
  replicas : Integer = 1
}
class Team {
  name : String
}

Greeter "0..*" -- "owner 1" Team
@enduml
```

The diagram says that a greeter has a greeting and a number of replicas, and that each greeter has exactly one owner,
which is a team. Modules F2 and F3 explain each line.

Check it from the repository root:

```bash
python tools/check.py F0 --target examples
```

The checker prints one line:

```text
PASS  F0-setup, examples
```

Draw it:

```bash
plantuml -tsvg part1-fundamentals/F0-setup/examples/F0_first_model.puml
```

PlantUML writes `F0_FirstModel.svg` beside the file. Open it in a browser.

## Step 4: Read an error

Make these changes to `examples/F0_first_model.puml` one at a time. After each change, run the check and read the
report. Undo the change before you make the next one.

| Change | What the checker reports |
| ------ | ------------------------ |
| Delete the `}` of `Greeter` | `F0_first_model.puml:7: syntax error: 'class Team {' is not an attribute or an operation...` |
| Change `Team` to `Teem` in the last line | `F0_first_model.puml:12: syntax error: Teem is not declared in this diagram` |
| Delete the colon in `replicas : Integer` | `F0_first_model.puml:6: syntax error: 'replicas Integer = 1' is not an attribute...` |
| Delete `@enduml` | `F0_first_model.puml:3: syntax error: F0_FirstModel has no @enduml` |

A missing bracket is reported at the next line that makes no sense. Look at the lines before the one in the message.

The misspelt class deserves a second look. PlantUML draws it without complaint, as a new empty class called `Teem`. The
course checker asks you to declare every element in the diagram, so it finds the mistake.

## Step 5: Do the exercise

Open [`exercise/F0_exercise.puml`](exercise/F0_exercise.puml). It has two TODO comments. Run the check on it:

```bash
python tools/check.py F0
```

Without `--target`, the checker reads your exercise:

```text
  fail     Translator: it needs the attribute replicas : Integer = 2.
  fail     Translator: it needs an association to Team, with "owner 1" at the Team end.
FAIL  F0-setup, exercise: 2 problems
```

These are problems in the model. The syntax is valid, but the model does not say what it needs to say. Complete each
TODO, then run the check again until it passes.

## Step 6: Commit and open a pull request

Commit your change and push it to your fork:

```bash
git add part1-fundamentals/F0-setup/exercise/F0_exercise.puml
git commit -m "F0: give the translator an owner and two replicas"
git push -u origin exercises/<your-name>
```

GitHub turns off Actions in a new fork. Open the **Actions** tab of your fork once and enable workflows.

On GitHub, open a pull request in your fork from your branch to the `main` branch of your fork. The workflow checks every
exercise that your branch changes. Ask another participant to review the diff.

## Common mistakes

- Running the checker from a folder other than the repository root. The paths in the commands are relative to the root.
- Fixing the line in a syntax error message, when the mistake is in the line before it.
- Opening the pull request against the course repository. GitHub suggests it by default, so change the base repository to
  your fork.
- Working on `main`. Create your branch first.

## Exercise

1. Complete the two TODOs in `exercise/F0_exercise.puml` until `python tools/check.py F0` passes. The starting file has 2
   problems.
2. Add a third class, `SpellChecker`, with one replica and an owner. Check and draw the diagram again.
3. Commit both changes on your branch and look at the result of `git diff main`.

The solution for step 1 is in [`solution/F0_solution.puml`](solution/F0_solution.puml).

## Further reading

- [PlantUML quick start](https://plantuml.com/starting)
- [`tools/README.md`](../../tools/README.md), with the syntax that the checker reads
