def check(m, r):
    for name in ("entity", "externalService"):
        r.expect(m.get(name, "stereotype") and m.rels("association", name, "Class", "extension"),
                 f"{name}: the profile needs this stereotype, with --> and <<extension>> to Class.")
    vendor = m.attribute("externalService", "vendor")
    r.expect(vendor and vendor.type == "String", "externalService: it needs the tag vendor : String.")
    for name, stereotype in (("Order", "entity"), ("CardProcessor", "externalService")):
        r.expect(m.get(name) and stereotype in m.get(name).stereotypes, f"{name}: it needs the stereotype {stereotype}.")
    r.expect(m.tag("CardProcessor", "vendor") == "PayCo", "CardProcessor: the tag vendor needs the value \"PayCo\".")
    for e in m.elements.values():
        for s in e.stereotypes:
            r.expect(m.get(s, "stereotype"), f"{e.name}: <<{s}>> is not a stereotype of the profile.")
    r.expect(not m.rels("dependency", src="Domain"), "Domain: it must depend on no other package.")
    for source in ("Web", "Payments"):
        r.expect(m.rels("dependency", source, "Domain"), f"{source}: it must still depend on Domain.")
