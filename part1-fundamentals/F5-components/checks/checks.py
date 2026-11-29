def check(m, r):
    op = m.operations("ProductEvents").get("ProductChanged")
    r.expect(m.get("ProductEvents", "interface") and op and op.is_signal and op.params == [("sku", "String")],
             "ProductEvents: it needs the reception + <<signal>> ProductChanged(sku : String).")
    r.expect("queryPort" in m.ports("Search"), "Search: it needs a port queryPort.")
    r.expect(m.rels("association", src="queryPort", dst="SearchApi") or m.rels("association", src="SearchApi", dst="queryPort"),
             "queryPort: it provides SearchApi, with --.")
    r.expect(m.rels(src="queryPort", dst="QueryService", stereotype="delegate"),
             "queryPort: it delegates to QueryService, with --> and <<delegate>>.")
    index = m.get("SearchIndex", "interface")
    r.expect(index and "Search" in index.containers, "Search: it needs the interface SearchIndex inside it.")
    for component, interface in (("QueryService", "SearchApi"), ("IndexBuilder", "SearchIndex"), ("IndexBuilder", "ProductEvents")):
        r.expect(interface in m.provided(component), f"{component}: it must provide {interface}, with --.")
    for component, interface in (("Storefront", "SearchApi"), ("QueryService", "SearchIndex"), ("Catalogue", "ProductEvents")):
        r.expect(interface in m.required(component), f"{component}: it must require {interface}, with --(.")
