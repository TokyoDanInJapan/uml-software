from compare import same_trigger


def words(effect):
    return " ".join((effect or "").split())


def check(m, r):
    for name in ("DoorJammed", "ReminderDue"):
        r.expect(m.get(name, "signal"), f"{name}: the model needs this signal.")

    def find(diagram, source, trigger, target):
        d = m.diagrams.get(diagram)
        return [t for t in (d.transitions if d else [])
                if (t.src, t.dst) == (source, target) and same_trigger(t.trigger, trigger)]

    def copied(diagram, original, leave_out=()):
        missing = [t for t in m.diagrams[original].transitions if (t.src, t.trigger) not in leave_out
                   and not any(words(x.effect) == words(t.effect) for x in find(diagram, t.src, t.trigger, t.dst))]
        r.expect(not missing, f"{diagram}: {len(missing)} transitions of {original} are missing, or have another effect.")

    for state in ("Depositing", "Collecting"):
        r.expect(find("S6_RobustCompartment", state, "DoorJammed", "OutOfService"),
                 f"S6_RobustCompartment: DoorJammed must lead from {state} to OutOfService.")
    copied("S6_RobustCompartment", "PH05_CompartmentLifecycle")
    copied("S6_ParcelWithReminder", "PH05_ParcelLifecycle", {("InLocker", "after(codeValidity)")})
    for source, trigger, target in (("InLocker", "after(48 h)", "Reminded"), ("Reminded", "ParcelCollected", "Collected"),
                                    ("Reminded", "after(24 h)", "Expired")):
        r.expect(find("S6_ParcelWithReminder", source, trigger, target),
                 f"S6_ParcelWithReminder: {trigger} must lead from {source} to {target}.")
    d = m.diagrams.get("S6_ParcelWithReminder")
    direct = [t for t in (d.transitions if d else []) if (t.src, t.dst) == ("InLocker", "Expired")]
    r.expect(not direct, "S6_ParcelWithReminder: InLocker no longer leads to Expired.")
    reminder = find("S6_ParcelWithReminder", "InLocker", "after(48 h)", "Reminded")
    r.expect(reminder and "send ReminderDue" in words(reminder[0].effect),
             "S6_ParcelWithReminder: the transition after 48 hours must send ReminderDue.")
