"""Read PlantUML files and build one UML model from all their diagrams.

The parser reads the part of PlantUML that the course uses, and it is stricter
than PlantUML on purpose. PlantUML draws almost anything. For example, it
creates a new class when a relationship names a class that does not exist. This
parser reports the line instead.

An element is identified by its name: the alias after `as`, or the name itself.
The same name in two diagrams is the same element, so its attributes,
operations, stereotypes and relationships add up. An instance, such as
`node "board : StandardBoard" as board`, belongs to its own diagram.

The parser uses the Python standard library only.
"""

from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass, field

NAME = r"[A-Za-z_]\w*"
STEREO = re.compile(r"<<\s*([^<>]+?)\s*>>")
MULTIPLICITY = re.compile(r"^(\*|\d+|\d+\.\.(\d+|\*))$")

# Keywords that declare a structural element, and the kind of element.
KINDS = {
    "class": "class", "abstract class": "class", "interface": "interface", "enum": "enumeration",
    "object": "object", "actor": "actor", "usecase": "usecase", "component": "component", "node": "node",
    "artifact": "artifact", "database": "database", "package": "package", "rectangle": "rectangle",
    "port": "port", "portin": "port", "portout": "port", "cloud": "cloud", "folder": "folder",
}
# A class with one of these keywords is an element of another kind.
CLASS_KEYWORDS = {
    "component": "component", "node": "node", "artifact": "artifact", "actor": "actor", "interface": "interface",
    "enumeration": "enumeration", "dataType": "dataType", "signal": "signal", "metaclass": "metaclass",
    "stereotype": "stereotype",
}
BODY_KINDS = {"class", "interface", "enumeration", "object"}
PARTICIPANTS = ("participant", "actor", "boundary", "control", "entity", "database", "queue")
FRAGMENTS = ("alt", "opt", "loop", "par", "break", "critical", "group")

IGNORED = re.compile(
    r"^(title|skinparam|hide|show|mainframe|left to right direction|top to bottom direction|caption|header|footer|"
    r"allowmixing|allow_mixing|set |scale|autonumber|autoactivate|!pragma|!theme|together)\b"
)

DECLARATION = re.compile(
    rf"^(?P<kw>abstract class|class|interface|enum|object|actor|usecase|component|node|artifact|database|"
    rf"package|rectangle|portin|portout|port|cloud|folder)\s+"
    rf"(?:\"(?P<label>[^\"]+)\"\s+as\s+(?P<alias>{NAME})|(?P<name>{NAME}))"
    r"(?P<stereos>(?:\s*<<[^<>]+>>)*)\s*(?P<open>\{)?\s*(?P<close>\})?$"
)
RELATION = re.compile(
    rf"^(?P<src>{NAME})(?:\s+\"(?P<sl>[^\"]*)\")?\s+"
    r"(?P<arrow>(?:<\||<|\*|o|\))?(?:-+(?:(?:left|right|up|down|l|r|u|d)?-+)?|\.+(?:(?:left|right|up|down|l|r|u|d)?\.+)?)(?:\|>|>|\*|o|\()?)"
    rf"\s+(?:\"(?P<dl>[^\"]*)\"\s+)?(?P<dst>{NAME})(?:\s*:\s*(?P<label>.+))?$"
)


@dataclass
class Place:
    path: pathlib.Path
    line: int
    diagram: str

    def __str__(self) -> str:
        return f"{self.path.name}:{self.line}"


@dataclass
class Attribute:
    name: str
    type: str | None
    multiplicity: str | None
    default: str | None
    visibility: str | None
    derived: bool
    place: Place


@dataclass
class Operation:
    name: str
    params: list[tuple[str, str | None]]
    returns: str | None
    visibility: str | None
    is_signal: bool
    place: Place


@dataclass
class Element:
    kind: str
    name: str
    label: str
    place: Place
    stereotypes: set[str] = field(default_factory=set)
    attributes: dict[str, Attribute] = field(default_factory=dict)
    operations: dict[str, Operation] = field(default_factory=dict)
    literals: list[str] = field(default_factory=list)
    tags: dict[str, str] = field(default_factory=dict)
    containers: set[str] = field(default_factory=set)
    diagrams: set[str] = field(default_factory=set)
    abstract: bool = False
    instance_of: str | None = None


@dataclass
class Relation:
    kind: str       # association, aggregation, composition, generalization, realization, dependency, socket
    src: str
    dst: str
    src_mult: str | None
    src_role: str | None
    dst_mult: str | None
    dst_role: str | None
    label: str
    stereotypes: set[str]
    directed: bool
    place: Place


@dataclass
class Message:
    src: str
    dst: str
    kind: str       # sync, async, reply
    text: str
    name: str
    path: tuple[str, ...]   # the combined fragments around the message
    place: Place


@dataclass
class Transition:
    src: str        # "[*]" is the initial pseudostate
    dst: str        # "[*]" is the final state
    trigger: str | None
    guard: str | None
    effect: str | None
    region: str     # the composite state and region, or "" at the top
    place: Place


@dataclass
class State:
    name: str
    label: str
    region: str
    pseudo: str | None
    behaviours: dict[str, str]
    place: Place


@dataclass
class Step:
    kind: str       # action, decision, fork, start, stop
    text: str
    lane: str | None
    branches: list[list["Step"]]
    labels: list[str]
    place: Place


@dataclass
class Diagram:
    kind: str       # structure, sequence, state, activity
    name: str
    path: pathlib.Path
    line: int
    elements: dict[str, Element] = field(default_factory=dict)      # every element that the diagram shows
    instances: dict[str, Element] = field(default_factory=dict)
    relations: list[Relation] = field(default_factory=list)
    participants: dict[str, Element] = field(default_factory=dict)
    messages: list[Message] = field(default_factory=list)
    states: dict[str, State] = field(default_factory=dict)
    transitions: list[Transition] = field(default_factory=list)
    steps: list[Step] = field(default_factory=list)
    lanes: list[str] = field(default_factory=list)
    title: str = ""     # the heading of the frame

    @property
    def owner(self) -> str | None:
        """The classifier that owns the behaviour, from a heading such as `stm Order::Lifecycle`."""
        match = re.match(rf"^\w+\s+({NAME})::", self.title)
        return match[1] if match else None


class SyntaxProblem(Exception):
    pass


class Model:
    """All the elements, relationships and behaviour of a set of diagrams."""

    def __init__(self) -> None:
        self.elements: dict[str, Element] = {}
        self.relations: list[Relation] = []
        self.diagrams: dict[str, Diagram] = {}
        self.errors: list[str] = []      # syntax errors
        self.conflicts: list[str] = []   # the diagrams contradict each other

    # -- look things up ------------------------------------------------------

    def get(self, name: str, kind: str | None = None) -> Element | None:
        element = self.elements.get(name)
        return element if element and (kind is None or element.kind == kind) else None

    def of_kind(self, *kinds: str) -> list[Element]:
        return [e for e in self.elements.values() if e.kind in kinds]

    def with_stereotype(self, name: str) -> list[Element]:
        return [e for e in self.elements.values() if name in e.stereotypes]

    def rels(self, kind: str | None = None, src: str | None = None, dst: str | None = None,
             stereotype: str | None = None) -> list[Relation]:
        return [r for r in self.relations
                if (kind is None or r.kind == kind) and (src is None or r.src == src)
                and (dst is None or r.dst == dst) and (stereotype is None or stereotype in r.stereotypes)]

    def between(self, a: str, b: str, *kinds: str) -> list[Relation]:
        """Relations between two elements, in either direction."""
        return [r for r in self.relations if {r.src, r.dst} == {a, b} and (not kinds or r.kind in kinds)]

    def end(self, relation: Relation, name: str) -> tuple[str | None, str | None]:
        """The multiplicity and the role at the end of the relation that touches `name`."""
        if relation.src == name:
            return relation.src_mult, relation.src_role
        return relation.dst_mult, relation.dst_role

    def ancestors(self, name: str) -> list[str]:
        """The element and everything that it specialises, nearest first."""
        found, todo = [], [name]
        while todo:
            current = todo.pop(0)
            if current not in found:
                found.append(current)
                todo += [r.dst for r in self.rels("generalization", src=current)]
        return found

    def descendants(self, name: str) -> list[str]:
        return [e for e in self.elements if name in self.ancestors(e)]

    def attribute(self, name: str, attribute: str) -> Attribute | None:
        for ancestor in self.ancestors(name):
            element = self.elements.get(ancestor)
            if element and attribute in element.attributes:
                return element.attributes[attribute]
        return None

    def tag(self, name: str, tag: str) -> str | None:
        element = self.elements.get(name)
        return element.tags.get(tag) if element else None

    def parts(self, name: str) -> dict[str, str]:
        """The role and the type of every part, with the inherited parts."""
        found: dict[str, str] = {}
        for ancestor in reversed(self.ancestors(name)):
            for r in self.rels("composition", src=ancestor):
                if r.dst_role:
                    found[r.dst_role] = r.dst
        return found

    def component_parts(self, name: str) -> list[tuple[str, int | None]]:
        """The components that are parts, with or without a role, and how many. None if the number is not fixed."""
        found: dict[tuple, tuple] = {}
        for ancestor in self.ancestors(name):
            for r in self.rels("composition", src=ancestor):
                if self.get(r.dst, "component"):
                    low, high = bounds(r.dst_mult)
                    found[(r.dst_role, r.dst)] = (r.dst, low if low == high else None)
        return list(found.values())

    def all_parts(self, name: str) -> set[str]:
        """The types of all the parts, at every depth."""
        found: set[str] = set()
        todo = [name]
        while todo:
            for ancestor in self.ancestors(todo.pop()):
                for r in self.rels("composition", src=ancestor):
                    if r.dst not in found:
                        found.add(r.dst)
                        todo.append(r.dst)
        return found

    def ports(self, name: str) -> list[str]:
        return [e.name for e in self.of_kind("port") if name in e.containers]

    def _ends(self, name: str) -> set[str]:
        found: set[str] = set()
        for ancestor in self.ancestors(name):
            found |= {ancestor, *self.ports(ancestor)}
        return found

    def provided(self, name: str) -> set[str]:
        """The interfaces that a component provides, itself or through a port."""
        found = set()
        for r in self.relations:
            for end, other in ((r.src, r.dst), (r.dst, r.src)):
                if self.get(other, "interface") and end in self._ends(name):
                    if (r.kind == "realization" and end == r.src) or (r.kind == "association" and not r.directed):
                        found.add(other)
        for interface in list(found):
            found |= {a for a in self.ancestors(interface)}
        return found

    def required(self, name: str) -> set[str]:
        """The interfaces that a component requires, itself or through a port."""
        return {r.dst for r in self.relations
                if r.src in self._ends(name) and self.get(r.dst, "interface")
                and (r.kind == "socket" or (r.kind == "dependency" and "use" in r.stereotypes))}

    def operations(self, name: str) -> dict[str, Operation]:
        found: dict[str, Operation] = {}
        for ancestor in reversed(self.ancestors(name)):
            if ancestor in self.elements:
                found |= self.elements[ancestor].operations
        return found

    # -- load ----------------------------------------------------------------

    def load(self, *paths: pathlib.Path) -> "Model":
        for path in paths:
            for diagram in parse_file(path, self.errors):
                self._merge(diagram)
        return self

    def _merge_relation(self, relation: Relation) -> None:
        """Two views of one association end must agree on its multiplicity."""
        for other in self.relations:
            if other.kind != relation.kind or {other.src, other.dst} != {relation.src, relation.dst}:
                continue
            for name in {relation.src, relation.dst}:
                (old, old_role), (new, role) = self.end(other, name), self.end(relation, name)
                if role and role == old_role and None not in (old, new) and bounds(old) != bounds(new):
                    self.conflicts.append(
                        f"{relation.place}: {role} has the multiplicity {new} here, but {old} in {other.place}")
        self.relations.append(relation)

    def _merge(self, diagram: Diagram) -> None:
        if diagram.name in self.diagrams:
            self.conflicts.append(f"{diagram.path.name}:{diagram.line}: another diagram is named {diagram.name}")
        self.diagrams[diagram.name] = diagram
        for relation in diagram.relations:
            self._merge_relation(relation)
        for element in diagram.elements.values():
            known = self.elements.get(element.name)
            if known is None:
                known = Element(element.kind, element.name, element.label, element.place)
                self.elements[element.name] = known
            elif known.kind != element.kind:
                self.conflicts.append(
                    f"{element.place}: {element.name} has the kind {element.kind} here, but {known.kind} in {known.place}")
                continue
            for name, attribute in element.attributes.items():
                before = known.attributes.setdefault(name, attribute)
                if before is attribute:
                    continue
                for what in ("type", "default", "visibility", "multiplicity"):
                    old, new = getattr(before, what), getattr(attribute, what)
                    if what == "multiplicity" and bounds(old) == bounds(new):
                        continue
                    if old is None:
                        setattr(before, what, new)
                    elif new is not None and old != new:
                        self.conflicts.append(
                            f"{attribute.place}: {element.name}.{name} does not match its declaration in {before.place}")
                if before.derived != attribute.derived:
                    self.conflicts.append(f"{attribute.place}: {element.name}.{name} is derived in one diagram only")
            for name, value in element.tags.items():
                if known.tags.get(name, value) != value:
                    self.conflicts.append(f"{element.place}: {element.name} has two values for {name}")
                known.tags.setdefault(name, value)
            for name, operation in element.operations.items():
                before = known.operations.get(name)
                if before and (before.params, before.returns, before.is_signal) != (
                        operation.params, operation.returns, operation.is_signal):
                    self.conflicts.append(
                        f"{operation.place}: {element.name}.{name}() does not match its declaration in {before.place}")
                known.operations.setdefault(name, operation)
            known.stereotypes |= element.stereotypes
            known.literals += [x for x in element.literals if x not in known.literals]
            known.containers |= element.containers
            known.diagrams.add(diagram.name)
            known.abstract |= element.abstract


# -- parsing ------------------------------------------------------------------


def parse_file(path: pathlib.Path, errors: list[str]) -> list[Diagram]:
    """Split a file into diagrams and parse each one."""
    diagrams: list[Diagram] = []
    block: list[tuple[int, str]] | None = None
    start, name = 0, ""
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if line.startswith("@startuml"):
            if block is not None:
                errors.append(f"{path.name}:{number}: syntax error: @startuml before the @enduml of {name}")
            name = line.removeprefix("@startuml").strip()
            if not re.fullmatch(NAME, name):
                errors.append(f"{path.name}:{number}: syntax error: give the diagram a name, such as @startuml MyDiagram")
                name = f"diagram_{number}"
            block, start = [], number
        elif line.startswith("@enduml"):
            if block is None:
                errors.append(f"{path.name}:{number}: syntax error: @enduml without @startuml")
                continue
            try:
                lines = strip_notes(block, path)
                diagram = Diagram(kind_of(lines), name, path, start)
                PARSERS[diagram.kind](diagram, lines)
                diagrams.append(diagram)
            except SyntaxProblem as problem:
                errors.append(str(problem))
            block = None
        elif block is not None:
            block.append((number, line))
        elif line and not line.startswith("'"):
            errors.append(f"{path.name}:{number}: syntax error: text outside @startuml and @enduml")
    if block is not None:
        errors.append(f"{path.name}:{start}: syntax error: {name} has no @enduml")
    elif not diagrams and not errors:
        errors.append(f"{path.name}:1: syntax error: the file has no diagram")
    return diagrams


def kind_of(block: list[tuple[int, str]]) -> str:
    lines = [line for _, line in block]
    if any(re.match(r"^participant\s+[\"\w]", x) for x in lines):
        return "sequence"
    if any(x.startswith("[*]") or re.match(r"^state\s+[\"\w]", x) for x in lines):
        return "state"
    if any(x == "start" or re.match(r"^:.*;$", x) for x in lines):
        return "activity"
    return "structure"


def strip_notes(block, path) -> list[tuple[int, str]]:
    """Remove comments, notes, legends and settings that only change the drawing."""
    kept, inside = [], None
    for number, line in block:
        if inside:
            if line in inside:
                inside = None
            continue
        if not line or line.startswith("'"):
            continue
        if re.match(r"^(note|floating note)\b", line):
            if not (re.search(r"\S\s*:\s*\S", line) or re.match(r'^note\s+"', line)):
                inside = ("end note", "endnote")
            continue
        if re.match(r"^legend\b", line):
            inside = ("end legend", "endlegend")
            continue
        if re.match(r"^ref over\b", line) and " : " not in line:
            inside = ("end ref",)
            continue
        if re.match(r"^skinparam\b.*\{$", line):
            inside = ("}",)
            continue
        kept.append((number, line))
    if inside:
        raise SyntaxProblem(f"{path.name}:{block[-1][0]}: syntax error: expected '{inside[0]}'")
    return kept


def read_heading(diagram: Diagram, line: str) -> None:
    """Keep the heading of the diagram frame, such as `stm Order::Lifecycle`."""
    if match := re.match(r"^(?:mainframe|title)\s+(.+)$", line):
        diagram.title = match[1].strip()


def fail(diagram: Diagram, number: int, text: str) -> None:
    raise SyntaxProblem(f"{diagram.path.name}:{number}: syntax error: {text}")


def valid_multiplicity(text: str) -> bool:
    if not MULTIPLICITY.match(text):
        return False
    low, _, high = text.partition("..")
    return not high or high == "*" or int(low) <= int(high)


def bounds(text: str | None) -> tuple[int, int | None]:
    """The lower and the upper bound of a multiplicity. The upper bound of * is None."""
    low, _, high = (text or "1").strip().partition("..")
    if low == "*":
        return 0, None
    return int(low), (None if high == "*" else int(high or low))


def end_label(text: str | None) -> tuple[str | None, str | None]:
    """Split the label of an association end into a multiplicity and a role."""
    mult = role = None
    for word in (text or "").split():
        if MULTIPLICITY.match(word):
            if not valid_multiplicity(word):
                raise SyntaxProblem(f"'{word}' is not a multiplicity")
            mult = word
        else:
            role = word.lstrip("+-#~")
    return mult, role


def parse_member(element: Element, line: str, compartment: str | None, place: Place, diagram: Diagram) -> None:
    text = re.sub(r"^\{(field|method|static|abstract)\}\s*", "", line)
    if element.kind == "enumeration":
        if not re.fullmatch(NAME, text):
            fail(diagram, place.line, f"'{line}' is not an enumeration literal")
        element.literals.append(text)
        return
    tag = re.fullmatch(rf"({NAME})\s*=\s*(.+)", text)
    if compartment is not None or element.kind == "object":
        if not tag:
            fail(diagram, place.line, f"'{line}' is not a value. Write name = value")
        text = tag[2].strip()
        element.tags[tag[1]] = text if element.kind == "object" else text.strip('"')
        return
    if not text:
        fail(diagram, place.line, f"'{line}' has no attribute or operation")
    visibility = None
    if text[:1] in "+-#~":
        visibility, text = text[0], text[1:].strip()
    signal = False
    if text.startswith("<<signal>>"):
        signal, text = True, text.removeprefix("<<signal>>").strip()
    operation = re.fullmatch(rf"({NAME})\s*\((.*)\)(?:\s*:\s*([\w\[\]\.\*]+))?", text)
    if operation:
        params = []
        for part in filter(None, (p.strip() for p in operation[2].split(","))):
            match = re.fullmatch(rf"({NAME})(?:\s*:\s*([\w\[\]\.\*]+))?", part)
            if not match:
                fail(diagram, place.line, f"'{part}' is not a parameter. Write name : Type")
            params.append((match[1], match[2]))
        if operation[1] in element.operations:
            fail(diagram, place.line, f"{element.name} has two operations {operation[1]}. The course does not use overloading")
        element.operations[operation[1]] = Operation(operation[1], params, operation[3], visibility, signal, place)
        return
    attribute = re.fullmatch(
        rf"(/)?\s*({NAME})(?:\s*:\s*({NAME}))?(?:\s*\[([^\]]+)\])?(?:\s*=\s*(.+))?", text)
    if not attribute or (tag and not attribute[3] and not attribute[1] and visibility is None):
        fail(diagram, place.line, f"'{line}' is not an attribute or an operation. Write name : Type")
    if attribute[4] and not valid_multiplicity(attribute[4].strip()):
        fail(diagram, place.line, f"[{attribute[4]}] is not a multiplicity")
    if attribute[2] in element.attributes:
        fail(diagram, place.line, f"{element.name} has two attributes {attribute[2]}")
    element.attributes[attribute[2]] = Attribute(
        attribute[2], attribute[3], attribute[4], attribute[5], visibility, bool(attribute[1]), place)


def parse_structure(diagram: Diagram, lines) -> None:
    stack: list[Element | None] = []
    body: Element | None = None
    compartment: str | None = None
    known: dict[str, Element] = {}
    pending: list[tuple[int, re.Match]] = []
    for number, line in lines:
        place = Place(diagram.path, number, diagram.name)
        if body is not None:
            if line == "}":
                body = compartment = None
            elif match := re.fullmatch(r"(\.\.|--|==|__)\s*(.*?)\s*(\.\.|--|==|__)?", line):
                compartment = match[2] or None
            else:
                parse_member(body, line, compartment, place, diagram)
            continue
        if line == "}":
            if not stack:
                fail(diagram, number, "'}' without '{'")
            stack.pop()
            continue
        read_heading(diagram, line)
        if IGNORED.match(line):
            continue
        if match := DECLARATION.match(line):
            kind = KINDS[match["kw"]]
            name = match["alias"] or match["name"]
            label = match["label"] or match["name"]
            stereotypes = set()
            for group in STEREO.findall(match["stereos"]):
                for word in (w.strip() for w in group.split(",")):
                    if kind == "class" and word in CLASS_KEYWORDS:
                        kind = CLASS_KEYWORDS[word]
                    else:
                        stereotypes.add(word)
            if name in known:
                fail(diagram, number, f"{name} is already declared in this diagram")
            element = Element(kind, name, label, place, stereotypes, abstract=match["kw"].startswith("abstract"))
            element.diagrams.add(diagram.name)
            if instance := re.fullmatch(rf"({NAME})?\s*:\s*({NAME})", label):
                element.instance_of = instance[2]
            element.containers |= {c.name for c in stack[-1:] if c}
            known[name] = element
            if element.instance_of:
                diagram.instances[name] = element
            else:
                diagram.elements[name] = element
            if match["open"] and not match["close"]:
                if match["kw"] in ("class", "abstract class", "interface", "enum", "object"):
                    body, compartment = element, None
                else:
                    stack.append(element)
            continue
        if match := RELATION.match(line):
            pending.append((number, match))
            continue
        fail(diagram, number, f"cannot read '{line}'")
    if stack or body:
        owner = body or stack[-1]
        fail(diagram, owner.place.line, f"{owner.name} has no closing '}}'")
    for number, match in pending:
        for end in (match["src"], match["dst"]):
            if end not in known:
                fail(diagram, number, f"{end} is not declared in this diagram")
        try:
            diagram.relations.append(make_relation(match, Place(diagram.path, number, diagram.name)))
        except SyntaxProblem as problem:
            fail(diagram, number, str(problem))


def make_relation(match: re.Match, place: Place) -> Relation:
    arrow, src, dst = match["arrow"], match["src"], match["dst"]
    src_label, dst_label = end_label(match["sl"]), end_label(match["dl"])
    dashed = "." in arrow
    left = re.match(r"^(<\||<|\*|o|\))?", arrow)[1] or ""
    right = re.search(r"(\|>|>|\*|o|\()?$", arrow)[1] or ""
    flip = False
    if "|" in left + right:
        kind, flip = ("realization" if dashed else "generalization"), bool(left)
    elif left == ")" or right == "(":
        kind, flip = "socket", bool(left)
    elif "*" in left + right:
        kind, flip = "composition", right == "*"
    elif "o" in left + right:
        kind, flip = "aggregation", right == "o"
    else:
        kind, flip = ("dependency" if dashed else "association"), left == "<"
    if flip:
        src, dst, src_label, dst_label = dst, src, dst_label, src_label
    label = (match["label"] or "").strip()
    return Relation(kind, src, dst, *src_label, *dst_label, STEREO.sub("", label).strip(),
                    set(STEREO.findall(label)), bool(left or right), place)


def parse_sequence(diagram: Diagram, lines) -> None:
    arrows = {"->": "sync", "->>": "async", "-->": "reply", "-->>": "reply"}
    stack: list[str] = []
    for number, line in lines:
        place = Place(diagram.path, number, diagram.name)
        read_heading(diagram, line)
        if IGNORED.match(line) or re.match(r"^(box\b|end box$|==|\.\.\.|\|\|\||activate |deactivate |ref over )", line):
            for match in re.finditer(rf"^(?:activate|deactivate) ({NAME})", line):
                if match[1] not in diagram.participants:
                    fail(diagram, number, f"{match[1]} is not a participant")
            continue
        declared = re.match(
            rf"^(?:create\s+)?({'|'.join(PARTICIPANTS)})\s+(?:\"([^\"]+)\"\s+as\s+({NAME})|({NAME}))((?:\s*<<[^<>]+>>)*)$", line)
        if declared:
            name, label = declared[3] or declared[4], declared[2] or declared[4]
            kind = "actor" if declared[1] == "actor" else "lifeline"
            element = Element(kind, name, label, place, set(STEREO.findall(declared[5])))
            instance = re.fullmatch(rf"({NAME})?\s*:\s*({NAME})", label)
            element.instance_of = instance[2] if instance else name
            diagram.participants[name] = element
            continue
        if line == "end":
            if not stack:
                fail(diagram, number, "'end' without a fragment")
            stack.pop()
            continue
        fragment = re.match(rf"^({'|'.join(FRAGMENTS)})\b\s*(.*)$", line)
        if fragment:
            stack.append(f"{fragment[1]} {fragment[2]}".strip())
            continue
        if re.match(r"^else\b", line):
            if not stack:
                fail(diagram, number, "'else' without 'alt' or 'par'")
            stack[-1] = re.sub(r"( #.*)?$", "", stack[-1]) + f" #{number} {line}"
            continue
        match = re.match(rf"^({NAME})\s*(-->>|-->|->>|->)\s*({NAME})\s*(?:\+\+|--)?\s*(?::\s*(.+))?$", line)
        if not match:
            fail(diagram, number, f"cannot read '{line}'")
        for end in (match[1], match[3]):
            if end not in diagram.participants:
                fail(diagram, number, f"{end} is not a participant of this diagram")
        text = (match[4] or "").strip()
        name = re.match(rf"({NAME})", text)
        diagram.messages.append(
            Message(match[1], match[3], arrows[match[2]], text, name[1] if name else "", tuple(stack), place))
    if stack:
        fail(diagram, lines[-1][0], f"the fragment '{stack[-1]}' has no 'end'")


def parse_state(diagram: Diagram, lines) -> None:
    stack: list[list] = []      # [composite state, region number]
    pending: list[Transition] = []

    def region() -> str:
        return f"{stack[-1][0]}/{stack[-1][1]}" if stack else ""

    def declare(name: str, label: str, pseudo: str | None, place: Place) -> State:
        if name in diagram.states:
            fail(diagram, place.line, f"the state {name} is already declared")
        diagram.states[name] = State(name, label, region(), pseudo, {}, place)
        return diagram.states[name]

    for number, line in lines:
        place = Place(diagram.path, number, diagram.name)
        read_heading(diagram, line)
        if IGNORED.match(line):
            continue
        if line == "}":
            if not stack:
                fail(diagram, number, "'}' without '{'")
            stack.pop()
            continue
        if re.fullmatch(r"--|\|\|", line):
            if not stack:
                fail(diagram, number, "a region separator outside a composite state")
            stack[-1][1] += 1
            continue
        declared = re.match(rf"^state\s+(?:\"([^\"]+)\"\s+as\s+({NAME})|({NAME}))\s*(?:<<(\w+)>>)?\s*(\{{)?$", line)
        if declared:
            name = declared[2] or declared[3]
            declare(name, declared[1] or name, declared[4], place)
            if declared[5]:
                stack.append([name, 1])
            continue
        behaviour = re.match(rf"^({NAME})\s*:\s*(entry|do|exit)\s*/\s*(.+)$", line)
        if behaviour:
            if behaviour[1] not in diagram.states:
                fail(diagram, number, f"the state {behaviour[1]} is not declared")
            diagram.states[behaviour[1]].behaviours[behaviour[2]] = behaviour[3].strip()
            continue
        moved = re.match(
            rf"^(\[\*\]|{NAME})\s+-(?:left|right|up|down|l|r|u|d)?-*>\s+(\[\*\]|{NAME})\s*(?::\s*(.+))?$", line)
        if not moved:
            fail(diagram, number, f"cannot read '{line}'")
        trigger, guard, effect = split_transition(moved[3] or "")
        pending.append(Transition(moved[1], moved[2], trigger, guard, effect, region(), place))
    if stack:
        fail(diagram, lines[-1][0], f"{stack[-1][0]} has no closing '}}'")
    for t in pending:
        for end in (t.src, t.dst):
            if end != "[*]" and end not in diagram.states:
                fail(diagram, t.place.line, f"the state {end} is not declared")
    diagram.transitions = pending


def split_transition(text: str) -> tuple[str | None, str | None, str | None]:
    """Split `trigger [guard] / effect`. Each part can be missing."""
    match = re.fullmatch(r"\s*([^\[/]*?)\s*(?:\[([^\]]*)\])?\s*(?:/\s*(.*))?", text)
    if not match:
        return text.strip() or None, None, None
    return match[1].strip() or None, (match[2] or "").strip() or None, (match[3] or "").strip() or None


def parse_activity(diagram: Diagram, lines) -> None:
    position = 0
    lane: str | None = None

    def block(stops: tuple[str, ...]) -> tuple[list[Step], str]:
        nonlocal position, lane
        steps: list[Step] = []
        while position < len(lines):
            number, line = lines[position]
            place = Place(diagram.path, number, diagram.name)
            if any(re.match(stop, line) for stop in stops):
                return steps, line
            position += 1
            read_heading(diagram, line)
            if IGNORED.match(line) or line == "detach" or line == "kill":
                continue
            if match := re.fullmatch(rf"\|({NAME})\|", line):
                lane = match[1]
                if lane not in diagram.lanes:
                    diagram.lanes.append(lane)
            elif line in ("start", "stop", "end"):
                steps.append(Step("start" if line == "start" else "stop", line, lane, [], [], place))
            elif match := re.fullmatch(r":(.+);(?:\s*<<(\w+)>>)?", line):
                steps.append(Step("action", match[1].strip(), lane, [], [], place))
            elif match := re.fullmatch(r"if\s*\((.+?)\)\s*then\s*(?:\((.*?)\))?", line):
                step = Step("decision", match[1], lane, [], [match[2] or ""], place)
                branch, ended = block((r"else\b", r"elseif\b", r"endif$"))
                step.branches.append(branch)
                while ended != "endif":
                    if not ended:
                        fail(diagram, number, "'if' has no 'endif'")
                    label = re.fullmatch(r"else\s*(?:\((.*)\))?|elseif\s*\((.+?)\)\s*then\s*(?:\((.*?)\))?", ended)
                    if not label:
                        fail(diagram, number, f"cannot read '{ended}'")
                    step.labels.append(label[1] or label[3] or "")
                    position += 1
                    branch, ended = block((r"else\b", r"elseif\b", r"endif$"))
                    step.branches.append(branch)
                position += 1
                steps.append(step)
            elif line == "fork":
                step = Step("fork", "", lane, [], [], place)
                branch, ended = block((r"fork again$", r"end fork$"))
                step.branches.append(branch)
                while ended != "end fork":
                    if not ended:
                        fail(diagram, number, "'fork' has no 'end fork'")
                    position += 1
                    branch, ended = block((r"fork again$", r"end fork$"))
                    step.branches.append(branch)
                position += 1
                steps.append(step)
            elif match := re.fullmatch(r"while\s*\((.+?)\)(?:\s*is\s*\((.*?)\))?", line):
                step = Step("loop", match[1], lane, [], [match[2] or ""], place)
                branch, ended = block((r"endwhile\b",))
                if not ended:
                    fail(diagram, number, "'while' has no 'endwhile'")
                step.branches.append(branch)
                position += 1
                steps.append(step)
            else:
                fail(diagram, number, f"cannot read '{line}'")
        return steps, ""

    diagram.steps, _ = block(())


PARSERS = {"structure": parse_structure, "sequence": parse_sequence, "state": parse_state, "activity": parse_activity}


def all_steps(steps: list[Step]) -> list[Step]:
    """Every step, with the steps inside decisions, forks and loops."""
    found = []
    for step in steps:
        found.append(step)
        for branch in step.branches:
            found += all_steps(branch)
    return found
