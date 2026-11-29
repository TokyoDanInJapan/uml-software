from compare import number, same_trigger
from rules import trigger_seconds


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
    r.expect(find("S6_ParcelWithReminder", "Reminded", "ParcelCollected", "Collected"),
             "S6_ParcelWithReminder: ParcelCollected must lead from Reminded to Collected.")
    a = m.attribute("BookingService", "reminderDelay")
    r.expect(a and a.type == "Hours" and number(a.default) == 48, "BookingService: it needs reminderDelay : Hours = 48.")
    d = m.diagrams.get("S6_ParcelWithReminder")
    transitions = d.transitions if d else []
    direct = [t for t in transitions if (t.src, t.dst) == ("InLocker", "Expired")]
    r.expect(not direct, "S6_ParcelWithReminder: InLocker no longer leads to Expired.")

    def hours(source, target):
        """The timeout between two states, from the values of the design."""
        for t in transitions:
            if (t.src, t.dst) == (source, target):
                seconds = trigger_seconds(m, d.owner, t.trigger)
                return None if seconds is None else seconds / 3600
        return None

    first, rest = hours("InLocker", "Reminded"), hours("Reminded", "Expired")
    validity = m.attribute("BookingService", "codeValidity")
    total = number(validity.default) if validity else None
    r.expect(first == 48, "S6_ParcelWithReminder: a timeout of 48 hours must lead from InLocker to Reminded.")
    r.expect(rest is not None and total is not None and abs(48 + rest - total) < 1e-9,
             "S6_ParcelWithReminder: the rest of the validity must lead from Reminded to Expired.")
    if a and first == 48 and rest is not None and total is not None:
        # The two timeouts add up to the validity, whatever the values are.
        for changed, value, wanted in ((validity, total + 28, total + 28), (a, 40, total)):
            before, changed.default = changed.default, str(value)
            try:
                found = (hours("InLocker", "Reminded") or 0) + (hours("Reminded", "Expired") or 0)
            finally:
                changed.default = before
            r.expect(abs(found - wanted) < 1e-9, f"S6_ParcelWithReminder: the two timeouts must follow {changed.name}.")
    reminder = [t for t in transitions if (t.src, t.dst) == ("InLocker", "Reminded")]
    r.expect(reminder and "send ReminderDue" in words(reminder[0].effect),
             "S6_ParcelWithReminder: the transition to Reminded must send ReminderDue.")
