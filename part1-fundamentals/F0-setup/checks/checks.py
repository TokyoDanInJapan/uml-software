def check(m, r):
    if r.expect(m.get("Translator", "class"), "Translator: keep the class Translator."):
        a = m.attribute("Translator", "replicas")
        r.expect(a and a.type == "Integer" and a.default == "2",
                 "Translator: it needs the attribute replicas : Integer = 2.")
    found = m.between("Translator", "Team", "association")
    r.expect(found and m.end(found[0], "Team") == ("1", "owner"),
             "Translator: it needs an association to Team, with \"owner 1\" at the Team end.")
