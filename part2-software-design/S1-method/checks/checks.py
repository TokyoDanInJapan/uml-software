from compare import number, one


def check(m, r):
    r.expect(m.get("incident", "stereotype") and m.rels(src="incident", dst="Class", stereotype="extension"),
             "incident: the profile needs this stereotype, with an <<extension>> to Class.")
    for name, kind, multiplicity in (("id", "String", None), ("severity", "Severity", None), ("affects", "String", None),
                                     ("timeToRestore", "Hours", "0..1")):
        a = m.attribute("incident", name)
        r.expect(a and a.type == kind and (a.multiplicity == multiplicity or multiplicity is None and one(a.multiplicity)), f"incident: it needs the tag {name} : {kind}"
                 + (f" [{multiplicity}]." if multiplicity else "."))
    s = m.get("Severity", "enumeration")
    r.expect(s and s.literals == ["minor", "major", "critical"], "Severity: it has the literals minor, major, critical.")
    e = m.get("INC_0042")
    r.expect(e and e.label == "Doors stay shut" and "incident" in e.stereotypes,
             "INC_0042: it needs to be a class with the label \"Doors stay shut\" and the stereotype incident.")
    for tag, value in (("id", "INC-0042"), ("severity", "critical"), ("affects", "DoorDriver"), ("timeToRestore", "1.5")):
        written = m.tag("INC_0042", tag)
        r.expect(written == value or number(value) is not None and number(written) == number(value), f"INC_0042: the tag {tag} needs the value {value}.")
