from compare import comparison


def check(m, r):
    e = m.get("SWR_04")
    r.expect(e and "softwareRequirement" in e.stereotypes, "SWR_04: the model needs this software requirement.")
    r.expect(m.tag("SWR_04", "subject") == "CloudBackend", "SWR_04: its subject is CloudBackend.")
    r.expect(comparison(m.tag("SWR_04", "constraint")) == ("notificationDelay", "<=", 45.0),
             "SWR_04: it needs the constraint \"notificationDelay <= 45\".")
    r.expect(m.rels("dependency", "SWR_04", "SR_03", "deriveReqt"), "SWR_04: it is derived from SR_03.")
    r.expect(m.rels("dependency", "CloudBackend", "SWR_04", "satisfy"), "CloudBackend: it claims to satisfy SWR_04.")
    t = m.get("TC_03")
    r.expect(t and "testCase" in t.stereotypes, "TC_03: the model needs this test case.")
    r.expect(m.rels("dependency", "TC_03", "SWR_04", "verify"), "TC_03: it verifies SWR_04.")
