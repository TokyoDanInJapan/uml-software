"""The rules of the ParcelHub model, one group for each view.

`tools/check.py` runs them on the case study, and on each Part 2 exercise
together with the views that the exercise builds on. A rule reads the merged
model of all the diagrams, so it can compare one view with another.
"""

from __future__ import annotations

import pathlib
import re
import sys
from dataclasses import dataclass, field

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))

from compare import comparison, duration, same_trigger  # noqa: E402
from evaluate import CannotEvaluate, evaluate, holds, names_in, typed, value  # noqa: E402
from umlmodel import Diagram, Model, Transition, all_steps  # noqa: E402

PRIMITIVES = {"String", "Integer", "Real", "Boolean"}
UML_KEYWORDS = {"use", "include", "extend", "manifest", "deploy", "delegate", "extension", "import", "create"}
METACLASS_OF = {"component": "Component", "node": "Node", "interface": "Interface", "class": "Class"}
REQUIREMENTS = {"stakeholderNeed", "systemRequirement", "softwareRequirement"}
UNIT_SECONDS = {"Seconds": 1, "Minutes": 60, "Hours": 3600}
METHODS = {"test", "inspection", "analysis", "demonstration"}


def short(element_or_name) -> str:
    return getattr(element_or_name, "name", element_or_name)


# -- view 00: the profile ------------------------------------------------------


def metaclass(m: Model, stereotype: str) -> str | None:
    for ancestor in m.ancestors(stereotype):
        for r in m.rels(src=ancestor, stereotype="extension"):
            return r.dst
    return None


def tag_definitions(m: Model, stereotype: str) -> dict:
    found = {}
    for ancestor in m.ancestors(stereotype):
        if ancestor in m.elements:
            found |= m.elements[ancestor].attributes
    return found


def is_type(m: Model, name: str) -> bool:
    name = re.sub(r"\[.*\]$", "", name)
    return name in PRIMITIVES or bool(
        m.get(name) and m.get(name).kind in ("dataType", "enumeration", "class", "signal", "component", "interface"))


def fits(m: Model, text: str, kind: str | None) -> bool:
    """Whether a written value fits a type."""
    element = m.get(kind or "")
    if element and element.kind == "enumeration":
        return text in element.literals
    if kind == "Boolean":
        return text in ("true", "false")
    if kind == "Integer":
        return bool(re.fullmatch(r"-?\d+", text))
    if kind == "Real" or (element and element.kind == "dataType" and not element.attributes):
        return bool(re.fullmatch(r"-?\d+(\.\d+)?", text))
    return True


def check_types(m: Model, r) -> None:
    """Rules for every model of the course: the types exist, and the values of objects fit."""
    for e in m.elements.values():
        for a in e.attributes.values():
            if a.type and not is_type(m, a.type):
                r.fail(f"{e.name}.{a.name}: the type {a.type} is not defined in any diagram.")
    for d in m.diagrams.values():
        for o in d.instances.values():
            if o.kind != "object" or not m.get(o.instance_of):
                continue
            for name, text in o.tags.items():
                a = m.attribute(o.instance_of, name)
                if a is None:
                    r.fail(f"{o.name}: {o.instance_of} has no attribute {name}.")
                elif not fits(m, text, a.type):
                    r.fail(f"{o.name}: the value {text} of {name} does not fit the type {a.type}.")


def check_profile(m: Model, r) -> None:
    for s in m.of_kind("stereotype"):
        if metaclass(m, s.name) is None:
            r.fail(f"{s.name}: A stereotype extends a metaclass, itself or through a more general stereotype.")
    for e in m.elements.values():
        tags = {}
        for s in sorted(e.stereotypes):
            if m.get(s, "stereotype") is None:
                r.fail(f"{e.name}: <<{s}>> is not a stereotype of the profile.")
                continue
            if m.get(s).abstract:
                r.fail(f"{e.name}: <<{s}>> is abstract. Use a more specific stereotype.")
            base = metaclass(m, s)
            if base and METACLASS_OF.get(e.kind) != base:
                r.fail(f"{e.name}: <<{s}>> extends {base}, but {e.name} is a {e.kind}.")
            tags |= tag_definitions(m, s)
        for tag in e.tags:
            if tag not in tags:
                r.fail(f"{e.name}: no stereotype of {e.name} has the tag {tag}.")
            elif not fits(m, e.tags[tag], tags[tag].type):
                r.fail(f"{e.name}: the value {e.tags[tag]} of the tag {tag} does not fit the type {tags[tag].type}.")
        for tag, definition in tags.items():
            if tag not in e.tags and not (definition.multiplicity or "1").startswith("0"):
                r.fail(f"{e.name}: the tag {tag} has no value.")
        for a in e.attributes.values():
            if not a.type:
                r.fail(f"{e.name}.{a.name}: An attribute has a type.")
            elif not is_type(m, a.type):
                r.fail(f"{e.name}.{a.name}: the type {a.type} is not defined in any diagram.")
    for rel in m.relations:
        for s in rel.stereotypes - UML_KEYWORDS:
            if m.get(s, "stereotype") is None or metaclass(m, s) != "Dependency":
                r.fail(f"{rel.src} to {rel.dst}: <<{s}>> is not a stereotype for dependencies.")
            elif rel.kind != "dependency":
                r.fail(f"{rel.src} to {rel.dst}: <<{s}>> needs a dependency, drawn with ..>")


# -- view 01: the context ------------------------------------------------------


def check_context(m: Model, r) -> None:
    use_cases = m.of_kind("usecase")
    for u in use_cases:
        if not u.containers:
            r.fail(f"{u.name}: A use case is drawn inside the boundary of its subject.")
        linked = [a for a in m.of_kind("actor") if m.between(a.name, u.name, "association")]
        reused = m.rels(dst=u.name, stereotype="include") or m.rels(src=u.name, stereotype="extend")
        if not linked and not reused:
            r.fail(f"{u.name}: A use case has an actor, or another use case includes it.")
    for a in m.of_kind("actor"):
        if not any(m.between(a.name, u.name, "association") for u in use_cases):
            r.fail(f"{a.name}: An actor takes part in at least one use case.")
        if not (m.provided(a.name) | m.required(a.name)):
            r.fail(f"{a.name}: An actor uses or provides at least one interface of the system context.")
    for rel in m.relations:
        for s in ("include", "extend"):
            if s in rel.stereotypes and rel.kind != "dependency":
                r.fail(f"{rel.src} to {rel.dst}: <<{s}>> needs a dependency, drawn with ..>")
    if len(m.with_stereotype("systemOfInterest")) != 1:
        r.fail("The model has exactly one system of interest.")


# -- view 02: requirements -----------------------------------------------------


def requirements(m: Model) -> list:
    return [e for e in m.elements.values() if e.stereotypes & REQUIREMENTS]


def check_requirements(m: Model, r) -> None:
    seen: dict[str, str] = {}
    for e in m.elements.values():
        if not e.stereotypes & (REQUIREMENTS | {"testCase", "testRun"}):
            continue
        identifier = e.tags.get("id")
        if identifier:
            if identifier.replace("-", "_") != e.name:
                r.fail(f"{e.name}: the id {identifier} and the name do not match.")
            if identifier in seen:
                r.fail(f"{e.name}: {seen[identifier]} has the id {identifier} too.")
            seen[identifier] = e.name
    for e in m.with_stereotype("stakeholderNeed"):
        who = e.tags.get("stakeholder")
        if who and not m.get(who, "actor"):
            r.fail(f"{e.name}: the stakeholder {who} is not an actor.")
        if not m.rels(dst=e.name, stereotype="deriveReqt"):
            r.fail(f"{e.name}: No system requirement is derived from this need.")
    for e in m.with_stereotype("systemRequirement") + m.with_stereotype("softwareRequirement"):
        if " shall " not in e.tags.get("text", " shall "):
            r.fail(f"{e.name}: The text of a requirement says what the subject shall do.")
        subject = e.tags.get("subject")
        if subject and not m.get(subject, "component"):
            r.fail(f"{e.name}: the subject {subject} is not a component.")
        elif subject and "constraint" in e.tags:
            try:
                for name in names_in(e.tags["constraint"]):
                    if not m.attribute(subject, name):
                        r.fail(f"{e.name}: {subject} has no attribute {name} to constrain.")
            except CannotEvaluate as problem:
                r.fail(f"{e.name}: {problem}")
        wanted = "stakeholderNeed" if "systemRequirement" in e.stereotypes else "systemRequirement"
        derived = [x for x in m.rels(src=e.name, stereotype="deriveReqt")
                   if m.get(x.dst) and wanted in m.get(x.dst).stereotypes]
        if not derived:
            kind = "stakeholder need" if wanted == "stakeholderNeed" else "system requirement"
            r.fail(f"{e.name}: This requirement is derived from no {kind}.")
        if "systemRequirement" in e.stereotypes and subject and m.get(subject) \
                and "systemOfInterest" not in m.get(subject).stereotypes:
            r.fail(f"{e.name}: The subject of a system requirement is the black box.")


# -- view 03: logical architecture ---------------------------------------------


def platforms(m: Model) -> list[str]:
    """The designs that realise the system of interest."""
    return [r.src for e in m.with_stereotype("systemOfInterest") for r in m.rels("generalization", dst=e.name)]


def design_components(m: Model) -> set[str]:
    found: set[str] = set()
    for p in platforms(m):
        found |= {p} | m.all_parts(p)
    for name in list(found):
        found |= set(m.descendants(name)) | set(m.ancestors(name))
    for name in list(found):
        found |= m.all_parts(name)
    return {n for n in found if m.get(n, "component")}


def check_architecture(m: Model, r) -> None:
    inside = design_components(m)
    for e in m.of_kind("component"):
        black_box = "systemOfInterest" in e.stereotypes
        packaged = m.rels(dst=e.name, stereotype="manifest")
        if e.name not in inside and not black_box and not packaged:
            r.fail(f"{e.name}: This component is part of no larger component.")
        kinds = [s for s in e.stereotypes if m.get(s, "stereotype") and metaclass(m, s) == "Component"]
        composite = any(m.rels("composition", src=a) for a in m.ancestors(e.name))
        if not kinds and not composite and not black_box:
            r.fail(f"{e.name}: A component has a kind, such as <<service>>.")
        if not black_box:
            for name, a in e.attributes.items():
                if a.default is None:
                    r.fail(f"{e.name}.{name}: A design attribute has a value.")
                    continue
                try:
                    if a.type == "MiB" and value(m, e.name, name) < 0:
                        r.fail(f"{e.name}.{name}: An amount of memory is not negative.")
                    value(m, e.name, name)
                except CannotEvaluate as problem:
                    r.fail(f"{e.name}.{name}: {problem}.")
    suppliers = {i for e in m.of_kind("component", "actor") for i in m.provided(e.name)}
    users = {i for e in m.of_kind("component", "actor") for i in m.required(e.name)}
    for i in m.of_kind("interface"):
        if i.name in users and i.name not in suppliers:
            r.fail(f"{i.name}: Something requires this interface, but nothing provides it.")
        if i.name not in users and i.name in suppliers and "03" in VIEWS_RUN \
                and not any(i.name in m.ancestors(u) for u in users) and not m.rels("generalization", src=i.name):
            r.fail(f"{i.name}: Something provides this interface, but nothing requires it.")
    for port in m.of_kind("port"):
        owner = next(iter(port.containers), None)
        targets = [x.dst for x in m.rels(src=port.name, stereotype="delegate")]
        if not targets:
            r.fail(f"{owner}.{port.name}: The port delegates to no part.")
        for t in targets:
            if t not in m.all_parts(owner):
                r.fail(f"{owner}.{port.name}: the port delegates to {t}, which is not a part of {owner}.")
        outside = {x.dst for x in m.rels("association", src=port.name) if m.get(x.dst, "interface")}
        needs = {x.dst for x in m.rels("socket", src=port.name)}
        if not outside | needs:
            r.fail(f"{owner}.{port.name}: The port has no interface.")
        for i in outside:
            if not any(i in m.provided(t) for t in targets):
                r.fail(f"{owner}.{port.name}: the port provides {i}, but no part behind it does.")
        for i in needs:
            if not any(i in m.required(t) for t in targets):
                r.fail(f"{owner}.{port.name}: the port requires {i}, but no part behind it does.")


# -- view 04: interfaces and data ----------------------------------------------


def check_interfaces(m: Model, r) -> None:
    for i in m.of_kind("interface"):
        if not m.operations(i.name):
            r.fail(f"{i.name}: An interface has at least one operation or reception.")
        kinds = [s for s in i.stereotypes if metaclass(m, s) == "Interface"]
        general = any(metaclass(m, s) == "Interface" for a in m.ancestors(i.name) if m.get(a)
                      for s in m.get(a).stereotypes)
        if not general:
            r.fail(f"{i.name}: An interface states its protocol, such as <<https>>.")
        elif len(kinds) > 1:
            r.fail(f"{i.name}: An interface has one protocol.")
        for op in m.operations(i.name).values():
            for name, kind in op.params:
                if not kind:
                    r.fail(f"{i.name}.{op.name}(): the parameter {name} has no type.")
                elif not is_type(m, kind):
                    r.fail(f"{i.name}.{op.name}(): the type {kind} is not defined in any diagram.")
            if op.returns and not is_type(m, op.returns):
                r.fail(f"{i.name}.{op.name}(): the type {op.returns} is not defined in any diagram.")
            if op.is_signal and op.returns:
                r.fail(f"{i.name}.{op.name}(): The sender of a signal does not wait, so a reception returns nothing.")
    used = {a.type for e in m.elements.values() for a in e.attributes.values()}
    for i in m.of_kind("interface"):
        for op in i.operations.values():
            used |= {re.sub(r"\[.*\]$", "", kind or "") for kind in [*(k for _, k in op.params), op.returns]}
    for e in m.of_kind("dataType"):
        if e.attributes and e.name not in used:
            r.fail(f"{e.name}: No operation uses this data type.")


# -- view 05: behaviour --------------------------------------------------------


def signals(m: Model) -> set[str]:
    found = {s.name for s in m.of_kind("signal")}
    for i in m.of_kind("interface"):
        found |= {o.name for o in i.operations.values() if o.is_signal}
    return found


def lifeline_type(m: Model, d: Diagram, name: str) -> str:
    return d.participants[name].instance_of or name


def check_sequence(m: Model, d: Diagram, r) -> None:
    for name, p in d.participants.items():
        kind = p.instance_of or name
        if not m.get(kind) or m.get(kind).kind not in ("component", "actor", "class"):
            r.fail(f"{d.name}: the lifeline {name} has the type {kind}, which is not in the model.")
            return
    waiting: list[tuple[str, str]] = []
    for x in d.messages:
        sender, receiver = lifeline_type(m, d, x.src), lifeline_type(m, d, x.dst)
        if x.kind == "reply":
            if (x.dst, x.src) in waiting:
                waiting.remove((x.dst, x.src))
            continue
        if x.src == x.dst:
            continue
        offered = {i: m.operations(i)[x.name] for i in m.provided(receiver) if x.name in m.operations(i)}
        if not offered:
            r.fail(f"{d.name}: {receiver} provides no interface with {x.name or 'an unnamed message'}.")
            continue
        if not set(offered) & {a for i in m.required(sender) for a in m.ancestors(i)}:
            r.fail(f"{d.name}: {sender} sends {x.name}, but does not require {' or '.join(sorted(offered))}.")
        operation = next(iter(offered.values()))
        if operation.is_signal != (x.kind == "async"):
            wanted = "->> (it is a signal)" if operation.is_signal else "-> (calls are synchronous in this course)"
            r.fail(f"{d.name}: the arrow of {x.name} must be {wanted}.")
        arguments = re.search(r"\((.*)\)", x.text)
        if arguments and len([a for a in arguments[1].split(",") if a.strip()]) != len(operation.params):
            r.fail(f"{d.name}: {x.name} takes {len(operation.params)} argument(s).")


def trigger_seconds(m: Model, owner: str | None, trigger: str | None) -> float | None:
    """The seconds of a time event. The duration is a number with a unit, or an expression of the owner."""
    if duration(trigger) is not None:
        return duration(trigger)
    match = re.fullmatch(r"after\s*\((.+)\)", trigger or "")
    try:
        result, unit = typed(m, owner, match[1]) if match and owner else (None, None)
    except CannotEvaluate:
        return None
    return result * UNIT_SECONDS[unit] if unit in UNIT_SECONDS else None


def transitions_from(d: Diagram, state: str) -> list[Transition]:
    """The transitions that can leave a state, with those of the states around it."""
    found, current = [], state
    while current:
        found += [t for t in d.transitions if t.src == current]
        region = d.states[current].region
        current = region.split("/")[0] if region else None
    return found


def check_state_machine(m: Model | None, d: Diagram, r, known: set[str] | None = None) -> None:
    """The rules for one state machine. Module F8 uses them too."""
    regions = {s.region for s in d.states.values()}
    for region in sorted(regions):
        initial = [t for t in d.transitions if t.src == "[*]" and t.region == region]
        if len(initial) != 1:
            where = f"the region of {region.split('/')[0]}" if region else "the top level"
            r.fail(f"{d.name}: {where} has {len(initial)} initial transitions, and needs exactly one.")
    reached: set[str] = set()
    todo = [t.dst for t in d.transitions if t.src == "[*]" and t.region == ""]
    while todo:
        state = todo.pop()
        if state == "[*]" or state in reached:
            continue
        reached.add(state)
        region = d.states[state].region
        if region:
            todo.append(region.split("/")[0])
        todo += [t.dst for t in d.transitions if t.src == state]
        todo += [t.dst for t in d.transitions if t.src == "[*]" and t.region.split("/")[0] == state]
    for s in d.states.values():
        if s.name not in reached:
            r.fail(f"{d.name}: nothing reaches the state {s.name}.")
        composite = any(x.region.split("/")[0] == s.name for x in d.states.values())
        if not transitions_from(d, s.name) and s.pseudo is None and not composite:
            r.fail(f"{d.name}: {s.name} is a dead end. Add a transition, or lead it to the final state.")
        mine = [t for t in d.transitions if t.src == s.name]
        for i, t in enumerate(mine):
            for other in mine[:i]:
                if same_trigger(t.trigger, other.trigger) and (
                        t.guard is None or other.guard is None or t.guard == other.guard):
                    r.fail(f"{d.name}: {s.name} has two transitions for {t.trigger or 'its completion'} "
                           "that can fire together.")
    if known is None:
        return
    for t in d.transitions:
        trigger = t.trigger or ""
        if trigger.startswith("after") and d.owner and trigger_seconds(m, d.owner, trigger) is None:
            r.fail(f"{d.name}: {d.owner} has no duration for {trigger}, so nothing says when it fires.")
        if trigger and not re.match(r"^(after|when)\(.+\)$", trigger) and trigger not in known:
            r.fail(f"{d.name}: the trigger {trigger} is not a signal of the model.")
    effects = [t.effect for t in d.transitions if t.effect]
    effects += [b for s in d.states.values() for b in s.behaviours.values()]
    for effect in effects:
        for sent in re.findall(r"\bsend (\w+)", effect):
            if sent not in known:
                r.fail(f"{d.name}: the effect sends {sent}, which is not a signal of the model.")


def check_activity(m: Model, d: Diagram, r) -> None:
    steps = all_steps(d.steps)
    if not d.steps or d.steps[0].kind != "start":
        r.fail(f"{d.name}: An activity begins with start.")
    if not any(s.kind == "stop" for s in steps):
        r.fail(f"{d.name}: An activity ends with stop.")
    allowed = m.all_parts(d.owner) | {d.owner} if d.owner else set()
    for s in steps:
        if s.kind == "action":
            if s.lane is None:
                r.fail(f"{d.name}: the action '{s.text}' is in no partition, so nothing performs it.")
            elif d.owner and s.lane not in allowed:
                r.fail(f"{d.name}: the action '{s.text}' runs on {s.lane}, outside {d.owner}.")
        if s.kind == "decision" and not all(s.labels):
            r.fail(f"{d.name}: each branch of the decision '{s.text}' has a label.")


def check_timeouts(m: Model, r) -> None:
    """A long duration of an owner is a timeout of one of its state machines, so the two cannot drift apart."""
    machines = [d for d in m.diagrams.values() if d.kind == "state" and d.owner]
    for owner in sorted({d.owner for d in machines}):
        used = " ".join(t.trigger or "" for d in machines if d.owner == owner for t in d.transitions)
        for a in (m.get(owner).attributes.values() if m.get(owner) else ()):
            if a.type in ("Hours", "Minutes") and not re.search(rf"after\(.*\b{a.name}\b.*\)", used):
                r.fail(f"{owner}.{a.name}: no state machine of {owner} uses this duration, with after({a.name}).")


def check_behaviour(m: Model, r) -> None:
    check_timeouts(m, r)
    for d in m.diagrams.values():
        if d.kind in ("state", "activity"):
            if not d.owner or not m.get(d.owner):
                r.fail(f"{d.name}: The frame names the classifier that owns the behaviour, such as "
                       f"'mainframe {'stm' if d.kind == 'state' else 'act'} BookingService::ParcelLifecycle'.")
            elif d.kind == "activity":
                check_activity(m, d, r)
        if d.kind == "state":
            check_state_machine(m, d, r, signals(m))
        if d.kind == "sequence":
            check_sequence(m, d, r)


# -- view 06: deployment -------------------------------------------------------


def manifested(m: Model, artifact: str) -> set[str]:
    """The components that an artifact packages, with their parts."""
    found: set[str] = set()
    for x in m.rels(src=artifact, stereotype="manifest"):
        found |= {x.dst} | m.all_parts(x.dst)
    return found


@dataclass
class Configuration:
    """One way to deploy ParcelHub. Diagrams with the same frame heading show the same configuration."""

    name: str
    instances: dict = field(default_factory=dict)
    placed: dict = field(default_factory=dict)      # artifact: the node that it is on
    files: set = field(default_factory=set)
    conflicts: list = field(default_factory=list)


def configurations(m: Model) -> list[Configuration]:
    found: dict[str, Configuration] = {}
    for d in m.diagrams.values():
        if d.kind != "structure" or not any(i.kind == "node" for i in d.instances.values()):
            continue
        name = d.title.split()[-1] if d.title else d.name
        c = found.setdefault(name, Configuration(name))
        c.files.add(d.path.name)
        for n, i in d.instances.items():
            if c.instances.setdefault(n, i).instance_of != i.instance_of:
                c.conflicts.append(f"{name}: the node {n} is a {c.instances[n].instance_of} and a {i.instance_of}.")
        for n, e in d.elements.items():
            if e.kind == "artifact":
                node = next(iter(e.containers), None)
                if c.placed.setdefault(n, node) != node:
                    c.conflicts.append(f"{name}: the artifact {n} is on {c.placed[n]} and on {node}.")
    return list(found.values())


def memory_of(m: Model, artifact: str) -> float:
    """The memory of the components that an artifact manifests. A component with no figure is an error."""
    for c in sorted(manifested(m, artifact)):
        parts = m.component_parts(c)
        if not m.get(c, "component"):
            continue
        own = value(m, c, "memoryFootprint")
        if parts and own != evaluate(m, c, "parts.memoryFootprint->sum()"):
            raise CannotEvaluate(f"{c}.memoryFootprint is not the sum of its parts")
    return sum(value(m, c, "memoryFootprint")
               for c in {x.dst for x in m.rels(src=artifact, stereotype="manifest")})


def check_deployment(m: Model, r) -> None:
    components = set()
    for p in platforms(m):
        components |= m.all_parts(p)
    components = {c for c in components if m.get(c, "component") and not any(
        m.get(p.dst, "component") for p in m.rels("composition", src=c))}
    for a in m.of_kind("artifact"):
        if not m.rels(src=a.name, stereotype="manifest"):
            r.fail(f"{a.name}: An artifact manifests at least one component.")
    for e in m.of_kind("node"):
        budget, ram = e.tags.get("memoryBudgetMiB"), e.tags.get("ramMiB")
        if budget and ram and fits(m, budget, "Integer") and fits(m, ram, "Integer") and 2 * int(budget) > int(ram):
            r.fail(f"{e.name}: the budget of {budget} MiB is more than half of the {ram} MiB.")
    points = [e.name for e in m.with_stereotype("variationPoint")]
    for d in configurations(m):
        placed = d.placed
        for conflict in d.conflicts:
            r.fail(conflict)
        for n, i in d.instances.items():
            if i.kind == "node" and not m.get(i.instance_of, "node"):
                r.fail(f"{d.name}: the node {n} has the type {i.instance_of}, which is not a node of the model.")
            elif i.kind == "node" and m.get(i.instance_of).abstract:
                r.fail(f"{d.name}: the node {n} has the abstract type {i.instance_of}. Pick a concrete type.")
        for a, node in placed.items():
            if node is None or node not in d.instances:
                r.fail(f"{d.name}: the artifact {a} is on no node.")
        for c in sorted(components):
            carriers = [a for a in placed if c in manifested(m, a)]
            if not carriers:
                r.fail(f"{d.name}: no artifact in this configuration contains {c}.")
            elif len(carriers) > 1:
                r.fail(f"{d.name}: {' and '.join(sorted(carriers))} both contain {c}.")
        for p in points:
            chosen = [n for n, i in d.instances.items() if i.instance_of in m.descendants(p)]
            if len(chosen) != 1:
                r.fail(f"{d.name}: the configuration picks {len(chosen)} options for {p}, and needs exactly one.")
        for n in d.instances:
            budget = m.tag(d.instances[n].instance_of or "", "memoryBudgetMiB")
            if budget:
                try:
                    need = sum(memory_of(m, a) for a, node in placed.items() if node == n)
                except CannotEvaluate as problem:
                    r.fail(f"{d.name}: {problem}.")
                    continue
                if not fits(m, budget, "Integer"):
                    continue    # the profile rule reports the value
                if need > float(budget):
                    r.fail(f"{d.name}: the software on {n} needs {need:.0f} MiB, against a budget of {budget} MiB.")


# -- view 07: verification -----------------------------------------------------


def claims(m: Model) -> list[tuple[str, str]]:
    return [(x.src, x.dst) for x in m.rels(stereotype="satisfy")]


def conforms(m: Model, element: str, subject: str | None) -> bool:
    return bool(subject) and (subject in m.ancestors(element))


def claim_problem(m: Model, element: str, requirement: str) -> str | None:
    """Why a claim cannot be right, whatever its values are."""
    if not m.get(requirement) or not m.get(requirement).stereotypes & REQUIREMENTS:
        return f"{element}: it claims to satisfy {requirement}, which is not a requirement."
    if not conforms(m, element, m.tag(requirement, "subject")):
        return f"{element}: {requirement} applies to {m.tag(requirement, 'subject')}, not to {element}."
    return None


def claim_result(m: Model, element: str, requirement: str):
    """True or False for a claim with a constraint, and None for one without."""
    constraint = m.tag(requirement, "constraint")
    return None if constraint is None else holds(m, element, constraint)


def test_cases(m: Model, requirement: str) -> list[str]:
    """The test cases that verify a requirement. Anything else that says so does not count."""
    return [x.src for x in m.rels(dst=requirement, stereotype="verify")
            if m.get(x.src) and "testCase" in m.get(x.src).stereotypes]


def test_runs(m: Model, test: str) -> list[str]:
    return [x.src for x in m.rels(dst=test, stereotype="executes")
            if m.get(x.src) and "testRun" in m.get(x.src).stereotypes]


def check_verification(m: Model, r) -> None:
    for e in m.with_stereotype("systemRequirement") + m.with_stereotype("softwareRequirement"):
        if not m.rels(dst=e.name, stereotype="satisfy"):
            r.fail(f"{e.name}: No element claims to satisfy this requirement.")
        if "constraint" not in e.tags and not test_cases(m, e.name):
            r.fail(f"{e.name}: This requirement has no constraint and no test case, so nothing checks it.")
    for element, requirement in claims(m):
        problem = claim_problem(m, element, requirement)
        if problem:
            r.fail(problem)
            continue
        try:
            if claim_result(m, element, requirement) is False:
                r.fail(f"{element}: the design does not satisfy {requirement} ({m.tag(requirement, 'constraint')}).")
        except CannotEvaluate as error:
            r.fail(f"{element}: cannot check {requirement}: {error}.")
    for stereotype, source, targets, text in (
            ("verify", "testCase", REQUIREMENTS, "a test case to a requirement"),
            ("executes", "testRun", {"testCase"}, "a test run to a test case")):
        for x in m.rels(stereotype=stereotype):
            ends = (m.get(x.src), m.get(x.dst))
            if not all(ends) or source not in ends[0].stereotypes or not ends[1].stereotypes & targets:
                r.fail(f"{x.src} to {x.dst}: <<{stereotype}>> leads from {text}.")
    for t in m.with_stereotype("testRun"):
        if len(m.rels(src=t.name, stereotype="executes")) != 1:
            r.fail(f"{t.name}: A test run executes exactly one test case.")
        if t.tags.get("verdict") in ("fail", "error"):
            r.fail(f"{t.name}: The verdict is {t.tags['verdict']}.")
        for x in m.rels(src=t.name, stereotype="executes"):
            for v in m.rels(src=x.dst, stereotype="verify"):
                limit = comparison(m.tag(v.dst, "constraint"))
                if "measured" in t.tags and limit and isinstance(limit[2], float) and fits(m, t.tags["measured"], "Real"):
                    within = evaluate(m, t.name, f"{t.tags['measured']} {limit[1]} {limit[2]!r}")
                    if within != (t.tags.get("verdict") == "pass"):
                        r.fail(f"{t.name}: The verdict is {t.tags.get('verdict')}, but {t.tags['measured']} "
                               f"{'meets' if within else 'misses'} the limit of {v.dst}.")
    for t in m.with_stereotype("testCase"):
        verified = m.rels(src=t.name, stereotype="verify")
        if not verified:
            r.fail(f"{t.name}: A test case verifies at least one requirement.")
        if t.tags.get("method") and t.tags["method"] not in METHODS:
            r.fail(f"{t.name}: The method is test, inspection, analysis or demonstration.")
        for x in verified:
            if t.tags.get("subject") and not conforms(m, t.tags["subject"], m.tag(x.dst, "subject")):
                r.fail(f"{t.name}: it exercises {t.tags['subject']}, but {x.dst} applies to {m.tag(x.dst, 'subject')}.")


# -- run -----------------------------------------------------------------------

RULES = {"00": check_profile, "01": check_context, "02": check_requirements, "03": check_architecture,
         "04": check_interfaces, "05": check_behaviour, "06": check_deployment, "07": check_verification}
VIEWS_RUN: set[str] = set()


def run(m: Model, report, views=None) -> None:
    VIEWS_RUN.clear()
    VIEWS_RUN.update(views or RULES)
    for view in sorted(VIEWS_RUN):
        RULES[view](m, report)
