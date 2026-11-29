from compare import one


def check(m, r):
    for name, fields in (("CancellationRequest", {"bookingId": "String"}),
                         ("CancellationResponse", {"bookingId": "String", "cancelled": "Boolean"})):
        e = m.get(name, "dataType")
        r.expect(e and {k: a.type for k, a in e.attributes.items()} == fields and all(
            one(a.multiplicity) for a in e.attributes.values()),
                 f"{name}: it is a data type with {' and '.join(f'{k} : {v}' for k, v in fields.items())}.")
    r.expect(m.get("CarrierApiV2", "interface") and m.rels("generalization", "CarrierApiV2", "CarrierApi"),
             "CarrierApiV2: it is an interface that specialises CarrierApi.")
    op = m.operations("CarrierApiV2").get("cancelBooking")
    r.expect(op and op.params == [("request", "CancellationRequest")] and op.returns == "CancellationResponse",
             "CarrierApiV2: it needs the operation cancelBooking.")
    r.expect("bookCompartment" in m.operations("CarrierApiV2"), "CarrierApiV2: it must inherit bookCompartment.")
    r.expect("CarrierApiV2" in m.provided("ApiGateway"), "ApiGateway: it must provide CarrierApiV2.")
    r.expect("CarrierApiV2" in m.required("CarrierSystem"), "CarrierSystem: it must require CarrierApiV2.")
