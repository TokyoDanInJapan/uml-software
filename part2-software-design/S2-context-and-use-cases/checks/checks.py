def check(m, r):
    for actor, use_case in (("CarrierSystem", "CancelBooking"), ("BuildingManager", "ViewLockerStatus")):
        r.expect(m.get(use_case, "usecase"), f"{use_case}: the model needs this use case.")
        r.expect(m.get(actor, "actor") and m.between(actor, use_case, "association"),
                 f"{actor}: it must take part in {use_case}.")
    r.expect("BuildingPortal" in m.provided("ParcelHubSystem"), "ParcelHubSystem: it must provide BuildingPortal.")
    r.expect("BuildingPortal" in m.required("BuildingManager"), "BuildingManager: it must require BuildingPortal.")
    op = m.operations("BuildingPortal").get("buildingStatus")
    r.expect(op and op.params == [("buildingId", "String")] and op.returns == "LockerStatus",
             "BuildingPortal: it needs the operation buildingStatus(buildingId : String) : LockerStatus.")
