from compare import comparison


def check(m, r):
    need, requirement = m.get("SN_05"), m.get("SR_08")
    r.expect(need and "stakeholderNeed" in need.stereotypes, "SN_05: the model needs this stakeholder need.")
    r.expect(m.tag("SN_05", "stakeholder") == "CarrierSystem", "SN_05: the stakeholder is CarrierSystem.")
    a = m.attribute("ParcelHubSystem", "bookingResponseTime")
    r.expect(a and a.type == "Seconds" and a.default is None,
             "ParcelHubSystem: it needs the attribute bookingResponseTime : Seconds, with no value.")
    r.expect(requirement and "systemRequirement" in requirement.stereotypes, "SR_08: the model needs this system requirement.")
    r.expect(comparison(m.tag("SR_08", "constraint")) == ("bookingResponseTime", "<=", 0.5),
             "SR_08: it needs a constraint of at most 0.5 on bookingResponseTime.")
    r.expect(m.rels("dependency", "SR_08", "SN_05", "deriveReqt"), "SR_08: it is derived from SN_05.")
