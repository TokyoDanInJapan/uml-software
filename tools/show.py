"""Print what a UML model says, as text.

Usage, from the repository root:

    python tools/show.py elements FILE...     Every element, with its kind and stereotypes
    python tools/show.py relations FILE...    Every relationship
    python tools/show.py interfaces FILE...   Who provides and who requires each interface
    python tools/show.py transitions FILE...  The transition table of each state machine
    python tools/show.py messages FILE...     The messages of each sequence diagram
    python tools/show.py trace FILE...        Requirements, claims and test cases
"""

from __future__ import annotations

import pathlib
import sys

sys.dont_write_bytecode = True
from umlmodel import Model  # noqa: E402


def table(header: list[str], rows: list[list[str]]) -> None:
    widths = [max(len(str(r[i])) for r in [header, *rows]) for i in range(len(header))]
    for row in [header, *rows]:
        print("  ".join(str(c).ljust(w) for c, w in zip(row, widths)).rstrip())


def elements(m: Model) -> None:
    table(["name", "kind", "stereotypes", "diagrams"],
          [[e.name, e.kind, ", ".join(sorted(e.stereotypes)), ", ".join(sorted(e.diagrams))]
           for e in sorted(m.elements.values(), key=lambda e: (e.kind, e.name))])


def relations(m: Model) -> None:
    def end(mult, role):
        return " ".join(x for x in (role, mult) if x)

    table(["from", "", "kind", "", "to", "label"],
          [[r.src, end(r.src_mult, r.src_role), r.kind, end(r.dst_mult, r.dst_role), r.dst,
            " ".join([f"<<{s}>>" for s in sorted(r.stereotypes)] + [r.label]).strip()] for r in m.relations])


def interfaces(m: Model) -> None:
    owners = [e.name for e in m.of_kind("component", "actor")]
    table(["interface", "provided by", "required by"],
          [[i.name, ", ".join(o for o in owners if i.name in m.provided(o)),
            ", ".join(o for o in owners if i.name in m.required(o))]
           for i in sorted(m.of_kind("interface"), key=lambda e: e.name)])


def transitions(m: Model) -> None:
    for d in m.diagrams.values():
        if d.kind == "state":
            print(f"== {d.title or d.name}")
            table(["from", "trigger", "guard", "effect", "to"],
                  [[t.src, t.trigger or "", t.guard or "", t.effect or "", t.dst] for t in d.transitions])


def messages(m: Model) -> None:
    for d in m.diagrams.values():
        if d.kind == "sequence":
            print(f"== {d.title or d.name}")
            table(["from", "to", "kind", "message"], [[x.src, x.dst, x.kind, x.text] for x in d.messages])


def trace(m: Model) -> None:
    rows = []
    for e in sorted(m.elements.values(), key=lambda e: e.tags.get("id", "")):
        if e.stereotypes & {"stakeholderNeed", "systemRequirement", "softwareRequirement"}:
            def names(found, end):
                return ", ".join(sorted(getattr(r, end) for r in found))
            rows.append([e.tags.get("id", e.name), e.label.removeprefix(e.tags.get("id", "")).strip(), names(m.rels(src=e.name, stereotype="deriveReqt"), "dst"),
                         names(m.rels(dst=e.name, stereotype="satisfy"), "src"),
                         names(m.rels(dst=e.name, stereotype="verify"), "src")])
    table(["id", "requirement", "derived from", "satisfied by", "verified by"], rows)


COMMANDS = {f.__name__: f for f in (elements, relations, interfaces, transitions, messages, trace)}


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        return 2
    model = Model().load(*(pathlib.Path(p) for p in sys.argv[2:]))
    for problem in model.errors + model.conflicts:
        print(problem, file=sys.stderr)
    COMMANDS[sys.argv[1]](model)
    return 1 if model.errors or model.conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
