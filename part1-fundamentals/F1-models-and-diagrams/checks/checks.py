def check(m, r):
    r.expect(m.get("StockService", "class"), "StockService: no class diagram declares the class StockService.")
    r.expect(not m.get("StokService"), "StokService: the class is spelt StockService.")
    r.expect(m.rels("realization", "StockService", "StockApi"), "StockService: it must realise StockApi.")
    r.expect(m.rels("dependency", "Basket", "StockApi", "use"), "Basket: it must use StockApi.")
    a = m.attribute("Basket", "itemCount")
    r.expect(a and a.type == "Integer", "Basket: itemCount is an Integer.")
    op = m.operations("StockApi").get("reserve") if m.get("StockApi") else None
    r.expect(op and op.params == [("sku", "String"), ("quantity", "Integer")] and op.returns == "Boolean",
             "StockApi: reserve takes sku : String and quantity : Integer, and returns a Boolean.")
    r.expect(m.get("StockApi", "interface"), "StockApi: it is an interface.")
    for d in m.diagrams.values():
        for x in d.messages:
            if x.kind != "reply":
                kind = d.participants[x.dst].instance_of
                if not any(x.name in m.operations(i) for i in m.provided(kind)):
                    r.fail(f"{d.name}: {kind} has no operation {x.name}.")
