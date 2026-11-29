from umlmodel import all_steps


def check(m, r):
    for name in ("RunTests", "RollBack"):
        u = m.get(name, "usecase")
        r.expect(u and "Pipeline" in u.containers, f"{name}: it needs to be a use case inside the pipeline.")
    r.expect(m.between("Approver", "ReleaseService", "association"), "Approver: it takes part in ReleaseService.")
    r.expect(m.rels("dependency", "ReleaseService", "RunTests", "include"),
             "ReleaseService: it includes RunTests. The arrow points to RunTests.")
    r.expect(m.rels("dependency", "RollBack", "ReleaseService", "extend"),
             "RollBack: it extends ReleaseService. The arrow points to ReleaseService.")
    d = m.diagrams.get("F6_Release")
    if not r.expect(d and d.kind == "activity", "F6_Release: keep this activity diagram."):
        return
    steps = all_steps(d.steps)
    kinds = [s.kind for s in d.steps]
    r.expect(kinds[:1] == ["start"] and kinds[-1:] == ["stop"], f"{d.name}: it begins with start and ends with stop.")
    forks = [s for s in steps if s.kind == "fork"]
    lanes = {tuple(sorted({x.lane for x in all_steps(b)})) for f in forks for b in f.branches}
    r.expect(forks and {("BuildServer",), ("SecurityScanner",)} <= lanes,
             f"{d.name}: it needs a fork, with one branch in BuildServer and one in SecurityScanner.")
    for word, lane in (("test", "BuildServer"), ("scan", "SecurityScanner"), ("deploy", "Cluster")):
        r.expect(any(word in s.text.lower() and s.lane == lane for s in steps if s.kind == "action"),
                 f"{d.name}: an action with the word '{word}' runs in {lane}.")
    decisions = [s for s in steps if s.kind == "decision"]
    r.expect(decisions and all(all(s.labels) and len(s.labels) == 2 for s in decisions),
             f"{d.name}: the decision needs two branches, each with a label.")
    if r.expect(decisions, f"{d.name}: it needs a decision."):
        branches = {label.strip().lower(): {x.lane for x in all_steps(b)}
                    for label, b in zip(decisions[0].labels, decisions[0].branches)}
        r.expect(branches.get("yes") == {"Cluster"}, f"{d.name}: the branch 'yes' deploys the image, in Cluster.")
        r.expect(branches.get("no") == {"BuildServer"}, f"{d.name}: the branch 'no' tells the developer, in BuildServer.")
        if forks:
            r.expect(steps.index(forks[0]) < steps.index(decisions[0]), f"{d.name}: the decision comes after the fork.")
