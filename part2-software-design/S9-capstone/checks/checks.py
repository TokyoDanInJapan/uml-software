"""Check that each deliverable of the capstone is there.

The rules of the case study check whether the deliverables fit together.
"""

from rules import configurations, trigger_seconds

CASE_STUDY = "PH0"


def check(m, r):
    def new(elements):
        return [e for e in elements if not e.place.path.name.startswith(CASE_STUDY)]

    def new_diagrams(kind):
        return [d for d in m.diagrams.values() if d.kind == kind and not d.path.name.startswith(CASE_STUDY)]

    chain = m.get("GroceryChain", "actor")
    r.expect(chain and any(m.between("GroceryChain", u.name, "association") for u in m.of_kind("usecase")),
             "step 1: GroceryChain is an actor with a use case.")
    r.expect(len(new(m.with_stereotype("stakeholderNeed"))) >= 1, "step 2: at least one new stakeholder need.")
    reqs = new(m.with_stereotype("systemRequirement"))
    r.expect(len(reqs) >= 3, "step 2: at least three new system requirements.")
    r.expect(len([e for e in reqs if "constraint" in e.tags]) >= 2, "step 2: at least two of them have a constraint.")
    r.expect(m.get("TemperatureMonitor", "component") and "TemperatureMonitor" in m.all_parts("LockerFirmware"),
             "step 3: TemperatureMonitor is a component in LockerFirmware.")
    r.expect(m.provided("TemperatureMonitor") | m.required("TemperatureMonitor"),
             "step 3: TemperatureMonitor provides or requires an interface.")
    r.expect(new(m.of_kind("interface")), "step 4: at least one new interface.")
    r.expect([e for e in new(m.of_kind("dataType")) if e.attributes], "step 4: at least one new data type with attributes.")
    timeouts = [(d, t) for d in new_diagrams("state") for t in d.transitions if 0 < (trigger_seconds(m, d.owner, t.trigger) or 0) <= 900]
    r.expect(timeouts, "step 5: a state machine with a timeout of at most 15 minutes.")
    r.expect(any("send " in (t.effect or "") or t.dst in d.states and "send " in d.states[t.dst].behaviours.get("entry", "")
                 for d, t in timeouts),
             "step 5: after the timeout, the state machine sends a signal, so that another component can act.")
    r.expect(new(m.with_stereotype("variationPoint")), "step 6: refrigeration is a variation point.")
    r.expect([c for c in configurations(m) if not any(f.startswith(CASE_STUDY) for f in c.files)], "step 6: a new configuration.")
    r.expect(new(m.with_stereotype("softwareRequirement")), "step 7: at least one new software requirement.")
    r.expect(new(m.with_stereotype("testCase")), "step 7: at least one new test case.")
    r.expect((r.target / "README.md").exists(), "step 8: a README.md with your design decisions and open questions.")
