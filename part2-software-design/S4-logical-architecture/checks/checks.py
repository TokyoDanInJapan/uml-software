from evaluate import CannotEvaluate, value


def check(m, r):
    e = m.get("AuditLogService", "component")
    r.expect(e and "service" in e.stereotypes, "AuditLogService: it needs to be a component and a <<service>>.")
    r.expect(m.tag("AuditLogService", "owningTeam") == "Security", "AuditLogService: the Security team owns it.")
    r.expect(m.rels("generalization", "AuditedCloudBackend", "CloudBackend"),
             "AuditedCloudBackend: it specialises CloudBackend.")
    r.expect(m.parts("AuditedCloudBackend").get("auditLog") == "AuditLogService",
             "AuditedCloudBackend: it owns an AuditLogService, with the role auditLog.")
    try:
        total = value(m, "AuditedCloudBackend", "notificationDelay")
        r.expect(abs(total - 20.65) < 1e-9, f"AuditedCloudBackend: notificationDelay is {total:g} s, and needs to be 20.65 s.")
        # Each stage of the path must count, so a slower stage must give a larger total.
        stages = [(s, "processingTime") for s in ("LockerFleetService", "BookingService", "AccessCodeService",
                                                  "NotificationService", "AuditLogService")]
        for stage, name in [*stages, ("NotificationService", "dispatchDelay")]:
            a = m.attribute(stage, name)
            if a is None:
                r.fail(f"{stage}: it needs a {name}.")
                continue
            before, a.default = a.default, f"{a.default} + 1"
            try:
                slower = value(m, "AuditedCloudBackend", "notificationDelay")
            finally:
                a.default = before
            r.expect(abs(slower - total - 1) < 1e-9,
                     f"AuditedCloudBackend: notificationDelay does not follow {stage}.{name}.")
    except CannotEvaluate as problem:
        r.fail(f"AuditedCloudBackend: notificationDelay has no value yet ({problem}).")
    for interface in ("BookingEvents", "CodeEvents"):
        r.expect(interface in m.provided("AuditLogService"), f"AuditLogService: it must provide {interface}.")
