"""Checks of registration (SR-REG-01): DOD-REG-01 to DOD-REG-07."""
import fixtures
from core import check

REJECTED = "domain_state_violation"


def rejected(world, answer, what):
    world.equal((answer.status, answer.get("code")), (409, REJECTED), what)


@check
def check_api_drone_registration(world):
    home = fixtures.location(world, "home")
    sent = {**fixtures.DRONE, "homeLocation": home}
    registered = world.api("operator").post("/drones", sent)
    world.equal(registered.status, 201, "registerDrone status")
    world.expect(isinstance(registered.get("id"), str), "the registered drone has an id")
    read = world.api("operator").get(f"/drones/{registered.get('id')}")
    world.equal(read.status, 200, "getDrone status")
    for source, answer in (("registerDrone", registered), ("getDrone", read)):
        for field, value in sent.items():
            got = answer.get(field)
            if field == "sensorPackages":
                got, value = sorted(got or []), sorted(value)
            world.equal(got, value, f"{field} in the answer of {source}")
    world.equal(read.get("tenant"), world.tenant, "tenant of the drone")


@check
def check_api_pad_registration(world):
    place = fixtures.location(world, "base")
    sent = {"location": place, "connectorType": "type_b"}
    registered = world.api("operator").post("/pads", sent)
    world.equal(registered.status, 201, "registerPad status")
    world.expect(isinstance(registered.get("id"), str), "the registered pad has an id")
    read = world.api("operator").get(f"/pads/{registered.get('id')}")
    world.equal(read.status, 200, "getPad status")
    for source, answer in (("registerPad", registered), ("getPad", read)):
        for field, value in sent.items():
            world.equal(answer.get(field), value, f"{field} in the answer of {source}")
    world.equal(read.get("decommissioned"), False, "decommissioned of a new pad")


@check
def check_api_new_drone_state(world):
    craft = fixtures.drone(world, fixtures.location(world, "home"))
    read = fixtures.read(world, f"/drones/{craft['id']}")
    for source, body in (("registerDrone", craft), ("getDrone", read)):
        world.equal(body.get("operationalState"), "idle", f"operationalState in {source}")
        world.equal(body.get("connectivity"), "lost", f"connectivity in {source}")
        world.expect("position" not in body, f"no position in {source}")
        world.expect("batteryPct" not in body, f"no batteryPct in {source}")
    _, page = fixtures.listed(world, "/incidents", drone=craft["id"])
    world.equal(page.get("totalItems"), 0, "incidents of a new drone")


@check
def check_api_drone_update_guard(world):
    craft, _, _ = fixtures.charging_drone(world)
    change = {**{field: craft[field] for field in fixtures.DRONE}, "homeLocation": craft["homeLocation"],
              "model": "Kestrel 5"}
    rejected(world, world.api("operator").put(f"/drones/{craft['id']}", change), "updateDrone while charging")
    world.equal(fixtures.read(world, f"/drones/{craft['id']}"), craft, "the drone after the rejected update")


@check
def check_api_drone_decommission_guard(world):
    craft = fixtures.returning_drone(world)
    answer = world.api("operator").post(f"/drones/{craft['id']}/decommission")
    rejected(world, answer, "decommissionDrone while returning")
    world.equal(fixtures.read(world, f"/drones/{craft['id']}"), craft,
                "the drone after the rejected decommissioning")


@check
def check_api_pad_guard(world):
    craft, berth, _ = fixtures.charging_drone(world)
    path = f"/pads/{berth['id']}"
    before = fixtures.read(world, path)
    world.reached(before.get("assignedDrone") == craft["id"], "the pad is assigned to the charging drone")
    change = {"location": before["location"], "connectorType": "type_c"}
    rejected(world, world.api("operator").put(path, change), "updatePad while a drone is assigned")
    rejected(world, world.api("operator").post(path + "/decommission"),
             "decommissionPad while a drone is assigned")
    world.equal(fixtures.read(world, path), before, "the pad after the rejected requests")


@check
def check_api_decommission_cancels_charge(world):
    place = fixtures.location(world, "base")
    berth = fixtures.pad(world, place)
    craft = fixtures.drone(world, place)
    fixtures.frame(world, craft["id"], 1, fixtures.at_location(place), 60)
    request = fixtures.charge_requested(world, craft["id"])
    request_path, pad_path = f"/charge-requests/{request['id']}", f"/pads/{berth['id']}"
    fixtures.settled(world, request_path, lambda r: r.get("status") == "pad_reserved", "a pad is reserved")
    fixtures.settled(world, pad_path, lambda p: p.get("assignedDrone") == craft["id"],
                     "the pad is held for the drone")
    fixtures.settled(world, f"/drones/{craft['id']}", lambda d: d.get("operationalState") == "idle",
                     "the drone is idle while its pad waits")

    answer = world.api("operator").post(f"/drones/{craft['id']}/decommission")
    world.equal((answer.status, answer.get("operationalState")), (200, "decommissioned"), "decommissionDrone")
    window, api = world.window(fixtures.FOLLOW_UP), world.api("operator")
    status = world.eventually(lambda: api.get(request_path).get("status"), lambda s: s == "cancelled", window)
    world.equal(status, "cancelled", "status of the charging request after decommissioning")
    released = world.eventually(lambda: api.get(pad_path).body,
                                lambda p: isinstance(p, dict) and "assignedDrone" not in p, window)
    world.expect(isinstance(released, dict) and "assignedDrone" not in released,
                 f"the pad is released after decommissioning; last read {released!r}")
    for kind, entity in (("charge_request.cancelled", request["id"]), ("drone.decommissioned", craft["id"])):
        found = world.eventually(lambda kind=kind, entity=entity: world.events(type=kind, entityId=entity),
                                 bool, window)
        world.expect(found, f"an event {kind} for {entity}")
