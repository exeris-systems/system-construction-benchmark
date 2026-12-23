"""What checks build before they judge: map, drones, pads and frames.

Everything here is a precondition. When the system does not get there the check fails with that
reason, and the gate's own expectations are never stated on a state that was not reached.
"""
from core import now

DRONE = {"model": "Kestrel 4", "payloadCapacityKg": 5, "rangeMetres": 20000,
         "sensorPackages": ["camera", "thermal_camera"], "connectorType": "type_a"}
FOLLOW_UP = "follow_up_delta_s"
DRONES, PADS, INCIDENTS, MISSIONS = "/drones", "/pads", "/incidents", "/missions"


def made(world, answer, what, status=201):
    world.reached(answer.status == status and isinstance(answer.get("id"), str),
                  f"{what} answered {answer.status}, expected {status} with an id")
    return answer.body


def location(world, label, take_off=2, landing=2):
    body = {"name": world.name(label), "takeOffSlots": take_off, "landingSlots": landing}
    return made(world, world.api("platform_administrator").post("/locations", body), "createLocation")["id"]


def corridor(world, one, other, metres=1000):
    body = {"endpoints": [one, other], "lengthMetres": metres}
    return made(world, world.api("platform_administrator").post("/corridors", body), "createCorridor")["id"]


def drone(world, home, **fields):
    body = {**DRONE, "homeLocation": home, **fields}
    return made(world, world.api("operator").post("/drones", body), "registerDrone")


def pad(world, at, connector="type_a"):
    body = {"location": at, "connectorType": connector}
    return made(world, world.api("operator").post("/pads", body), "registerPad")


def at_location(place):
    return {"kind": "at_location", "location": place}


def docked(pad_id, place):
    return {"kind": "docked", "pad": pad_id, "location": place}


def on_corridor(corridor_id):
    return {"kind": "on_corridor", "corridor": corridor_id}


def frame(world, drone_id, sequence, position, battery, session=1):
    """Sends one frame that the check needs processed as current."""
    body = {"drone": drone_id, "session": session, "sequence": sequence, "deviceTimestamp": now(),
            "position": position, "batteryPct": battery}
    answer = world.send("reportTelemetry", body)
    world.reached(answer.status == 200 and answer.get("outcome") == "current",
                  f"frame {session}/{sequence} answered {answer.status} {answer.body!r}, expected current")


def read(world, path, role="operator"):
    answer = world.api(role).get(path)
    world.reached(answer.status == 200, f"GET {path} answered {answer.status}, expected 200")
    return answer.body


def settled(world, path, holds, what):
    """Reads `path` until `holds(body)` within the follow-up window; a precondition."""
    api = world.api("operator")
    body = world.eventually(lambda: api.get(path).body, lambda b: isinstance(b, dict) and holds(b),
                            world.window(FOLLOW_UP))
    world.reached(isinstance(body, dict) and holds(body), f"{what}; last read {body!r}")
    return body


def charge_requested(world, drone_id):
    answer = world.api("operator").post(f"/drones/{drone_id}/charge-requests")
    return made(world, answer, "requestCharging", status=200)


def charging_drone(world):
    """A drone charging at a pad of its own tenant: (drone, pad, charge request)."""
    place = location(world, "base")
    berth = pad(world, place)
    craft = drone(world, place)
    frame(world, craft["id"], 1, docked(berth["id"], place), 50)
    request = charge_requested(world, craft["id"])
    craft = settled(world, f"/drones/{craft['id']}", lambda d: d.get("operationalState") == "charging",
                    "the drone is charging")
    return craft, berth, request


def returning_drone(world):
    """A drone sent to a pad at another location, so that it is returning."""
    home, away = location(world, "home"), location(world, "away")
    pad(world, away)
    craft = drone(world, home)
    frame(world, craft["id"], 1, at_location(home), 60)
    charge_requested(world, craft["id"])
    return settled(world, f"/drones/{craft['id']}", lambda d: d.get("operationalState") == "returning",
                   "the drone is returning")


def listed(world, path, role="operator", **query):
    """One page of a list, as a precondition: (items, whole body)."""
    answer = world.api(role).get(path, **query)
    world.reached(answer.status == 200 and isinstance(answer.get("items"), list),
                  f"GET {path} {query} answered {answer.status}, expected a page")
    return answer.body["items"], answer.body


def ids(items):
    return [item.get("id") for item in items]
