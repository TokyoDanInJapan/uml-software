import importlib.util
import pathlib

from umlmodel import Model

CASES = pathlib.Path(__file__).parent / "cases"


def load_rule(path):
    spec = importlib.util.spec_from_file_location("learner_rule", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.problems


def check(m, r):
    for artifact, component in (("QueryServiceImage", "QueryService"), ("IndexBuilderImage", "IndexBuilder")):
        r.expect(m.get(artifact, "artifact") and m.rels(src=artifact, dst=component, stereotype="manifest"),
                 f"{artifact}: it needs to be an artifact that manifests {component}.")
    d = m.diagrams.get("F9_Production")
    if r.expect(d, "F9_Production: keep this diagram."):
        for artifact, kind in (("QueryServiceImage", "Cluster"), ("IndexBuilderImage", "BatchHost")):
            e = d.elements.get(artifact)
            nodes = {d.instances[n].instance_of for n in (e.containers if e else ()) if n in d.instances}
            r.expect(kind in nodes, f"F9_Production: {artifact} must be on a node of type {kind}.")
        r.expect([x for x in d.relations if x.kind == "association" and {d.instances[n].instance_of for n in (x.src, x.dst) if n in d.instances} == {"Cluster", "BatchHost"}],
                 "F9_Production: the two nodes need a communication path, drawn with --.")
    for case in sorted(CASES.glob("*.puml")):
        try:
            found = list(load_rule(r.target / "rule.py")(Model().load(case)))
        except Exception as problem:  # a mistake in the learner's rule
            r.fail(f"rule.py: {case.name} stops it with {type(problem).__name__}: {problem}")
            continue
        if case.name.startswith("good"):
            r.expect(not found, f"rule.py: it reports a problem in {case.name}, which has none.")
        else:
            r.expect(any("ReportImage" in str(x) for x in found) and len(found) == 1,
                     f"rule.py: in {case.name}, it must report ReportImage and nothing else.")
