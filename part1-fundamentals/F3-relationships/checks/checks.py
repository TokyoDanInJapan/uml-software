def check(m, r):
    found = m.between("Team", "Engineer", "association")
    r.expect(found and m.end(found[0], "Engineer") == ("1..*", "members") and m.end(found[0], "Team") == ("1", "team"),
             "Team: it needs an association to Engineer, with \"team 1\" and \"members 1..*\" at the ends.")
    found = m.rels("composition", "Service", "Endpoint")
    r.expect(found and m.end(found[0], "Endpoint") == ("1..*", "endpoints"),
             "Service: it needs a composition of endpoints, with the diamond at Service.")
    r.expect(m.rels("generalization", "Service", "Deployable"), "Service: it specialises Deployable, with --|>.")
    r.expect(m.rels("realization", "Service", "Monitored"), "Service: it realises Monitored, with ..|>.")
    found = [x for x in m.rels("association", "Incident", "Service") if x.directed]
    r.expect(found and m.end(found[0], "Service") == ("1..*", "affected"),
             "Incident: it needs an association that is navigable to Service, with \"affected 1..*\".")
    r.expect(m.rels("dependency", "Incident", "AlertFormatter", "use"), "Incident: it uses AlertFormatter, with ..> and <<use>>.")
