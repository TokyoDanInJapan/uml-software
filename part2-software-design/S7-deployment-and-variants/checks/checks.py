from compare import number


def check(m, r):
    r.expect(m.get("SatelliteModem", "node") and m.rels("generalization", "SatelliteModem", "NetworkConnection"),
             "SatelliteModem: it is a node that specialises NetworkConnection.")
    e = m.get("SatelliteModemDriver", "component")
    a = m.attribute("SatelliteModemDriver", "memoryFootprint") if e else None
    r.expect(e and "firmware" in e.stereotypes and a and a.type == "MiB" and number(a.default) == 20,
             "SatelliteModemDriver: it is a <<firmware>> component with memoryFootprint : MiB = 20.")
    d = m.diagrams.get("S7_RuralNetwork")
    if r.expect(d, "S7_RuralNetwork: keep this diagram."):
        types = {i.instance_of for i in d.instances.values()}
        for kind in ("SatelliteModem", "PublicCluster", "ManagedDatabase"):
            r.expect(kind in types, f"S7_RuralNetwork: it needs a node of type {kind}.")
        boards = [n for n, i in d.instances.items() if i.instance_of in m.descendants("LockerBoard")]
        for artifact in ("LockerFirmwareImage", "SatelliteDriverImage"):
            x = d.elements.get(artifact)
            r.expect(x and x.containers & set(boards), f"S7_RuralNetwork: {artifact} must be on the board.")
    r.expect(m.get("LargeBoard", "node") and number(m.tag("LargeBoard", "memoryBudgetMiB")) == 512,
             "LargeBoard: it is a node with a memory budget of 512 MiB.")
