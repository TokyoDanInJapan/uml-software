def check(m, r):
    def attribute(name, text, test):
        a = m.attribute("Order", name)
        r.expect(a and test(a), f"Order: it needs {text}.")

    if r.expect(m.get("Order", "class"), "Order: keep the class Order."):
        attribute("number", "+ number : String", lambda a: a.visibility == "+" and a.type == "String")
        attribute("status", "+ status : OrderStatus = placed",
                  lambda a: a.visibility == "+" and a.type == "OrderStatus" and a.default == "placed")
        attribute("notes", "+ notes : String [0..*]",
                  lambda a: a.visibility == "+" and a.type == "String" and a.multiplicity in ("*", "0..*"))
        attribute("itemCount", "the derived attribute /itemCount : Integer",
                  lambda a: a.derived and a.type == "Integer")
        for name, params, returns in (("cancel", [("reason", "String")], "Boolean"), ("total", [], "Money")):
            op = m.operations("Order").get(name)
            r.expect(op and op.params == params and op.returns == returns and op.visibility == "+",
                     f"Order: it needs the public operation {name}, as the TODO gives it.")
    e = m.get("OrderStatus", "enumeration")
    r.expect(e and sorted(e.literals) == ["cancelled", "dispatched", "paid", "placed"],
             "OrderStatus: it is an enumeration with the four literals that the TODO gives.")
    money = m.get("Money", "dataType")
    r.expect(money and {k: v.type for k, v in money.attributes.items()} == {"pence": "Integer", "currency": "String"},
             "Money: it is a data type with pence : Integer and currency : String.")
