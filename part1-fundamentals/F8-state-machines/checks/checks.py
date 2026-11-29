from compare import same_guard, same_trigger
from rules import check_state_machine


def check(m, r):
    d = m.diagrams.get("F8_JobLifecycle")
    if not r.expect(d and d.kind == "state", "F8_JobLifecycle: keep this state machine."):
        return
    check_state_machine(m, d, r)

    def find(source, target, trigger):
        return [t for t in d.transitions if (t.src, t.dst) == (source, target) and same_trigger(t.trigger, trigger)]

    for source, target, trigger in (("Queued", "Running", "Dispatch"), ("Queued", "Cancelled", "Cancel"),
                                    ("Running", "Succeeded", "Completed"), ("Running", "Failed", "Failure"),
                                    ("Running", "Failed", "after(10 min)")):
        r.expect(find(source, target, trigger), f"{d.name}: {trigger} must lead from {source} to {target}.")
    for target, guard in (("Queued", "retries < maxRetries"), ("DeadLetter", "retries >= maxRetries")):
        found = find("Failed", target, "Retry")
        r.expect(found and same_guard(found[0].guard, guard),
                 f"{d.name}: Retry must lead from Failed to {target}, with the guard [{guard}].")
    found = find("Failed", "Queued", "Retry")
    effect = "".join((found[0].effect or "").split()) if found else ""
    r.expect(effect in ("retries=retries+1", "retries=1+retries"),
             f"{d.name}: the retry to Queued must count, with the effect retries = retries + 1.")
    initial = [t for t in d.transitions if t.src == "[*]"]
    r.expect(initial and "".join((initial[0].effect or "").split()) == "retries=0",
             f"{d.name}: the initial transition must set retries = 0.")
    for source in ("Succeeded", "DeadLetter", "Cancelled"):
        r.expect(find(source, "[*]", None), f"{d.name}: {source} must lead to the final state.")
    behaviours = d.states["Running"].behaviours if "Running" in d.states else {}
    for moment, word in (("entry", "start"), ("exit", "stop")):
        r.expect(word in behaviours.get(moment, "").lower() and "timer" in behaviours.get(moment, "").lower(),
                 f"{d.name}: the {moment} behaviour of Running must {word} the timer.")
