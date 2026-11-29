EXPECTED = [("signIn", "Shopper", "SignInService", "sync", 2), ("findUser", "SignInService", "UserDatabase", "sync", 1),
            ("SignInFailed", "SignInService", "AuditLog", "async", 1)]


def check(m, r):
    d = m.diagrams.get("F7_SignIn")
    if not r.expect(d and d.kind == "sequence", "F7_SignIn: keep this sequence diagram."):
        return

    def kind(name):
        return d.participants[name].instance_of

    types = {p.instance_of for p in d.participants.values()}
    for name in ("UserDatabase", "AuditLog"):
        r.expect(name in types, f"{d.name}: it needs a lifeline of type {name}.")
    known = {o.name for i in m.of_kind("interface") for o in i.operations.values()}
    places = {}
    for i, x in enumerate(d.messages):
        if x.kind == "reply":
            continue
        r.expect(x.name in known, f"{d.name}: no interface has the operation {x.name}.")
        places.setdefault(x.name, i)
    for name, source, target, arrow, count in EXPECTED:
        x = d.messages[places[name]] if name in places else None
        if r.expect(x and (kind(x.src), kind(x.dst)) == (source, target), f"{d.name}: {source} must send {name} to {target}."):
            r.expect(x.kind == arrow, f"{d.name}: the arrow of {name} must be {'->' if arrow == 'sync' else '->>'}.")
            inside = x.text[len(name):].strip()
            arguments = [a for a in inside.strip("()").split(",") if a.strip()]
            r.expect(len(arguments) == count, f"{d.name}: {name} takes {count} argument(s).")
    order = [places[n] for n, *_ in EXPECTED if n in places]
    r.expect(order == sorted(order), f"{d.name}: the order of the messages is signIn, findUser, SignInFailed.")
    replies = [(i, x) for i, x in enumerate(d.messages) if x.kind == "reply"]
    found = places.get("findUser", len(d.messages))
    first = min((i for i, x in replies if kind(x.dst) == "Shopper"), default=len(d.messages))
    r.expect(any(found < i < first and kind(x.src) == "UserDatabase" and kind(x.dst) == "SignInService" for i, x in replies),
             f"{d.name}: findUser needs a reply, before the reply to the shopper.")
    operands = {x.path for i, x in replies if i > found and kind(x.dst) == "Shopper" and kind(x.src) == "SignInService"
                and x.path and x.path[-1].startswith("alt")}
    r.expect(len(operands) == 2, f"{d.name}: each operand of the alt fragment needs a reply to the shopper.")
    if "SignInFailed" in places:
        path = d.messages[places["SignInFailed"]].path
        r.expect(path and "else" in path[-1], f"{d.name}: SignInFailed belongs in the second operand.")
