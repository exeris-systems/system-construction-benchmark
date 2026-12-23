"""Checks of validation (SR-VAL-01): DOD-VAL-01 to DOD-VAL-03."""
import fixtures
from core import check

INVALID = "validation_error"


def invalid(world, answer, what):
    world.equal((answer.status, answer.get("code")), (400, INVALID), what)


def named(world, answer, fields, what):
    """The validation error names every one of `fields`."""
    invalid(world, answer, what)
    listed = answer.get("fields")
    got = {entry.get("field") for entry in listed if isinstance(entry, dict)} if isinstance(listed, list) else set()
    world.expect(set(fields) <= got, f"{what} names {sorted(fields)}; it names {sorted(map(str, got))}")


def without(body, field):
    return {name: value for name, value in body.items() if name != field}


@check
def check_api_validation_rejects(world):
    home = fixtures.location(world, "home")
    good = {**fixtures.DRONE, "homeLocation": home}
    operator = world.api("operator")
    cases = (("without a model", without(good, "model")),
             ("with a range of zero", {**good, "rangeMetres": 0}),
             ("with an unknown connector type", {**good, "connectorType": "type_z"}),
             ("with a payload capacity that is text", {**good, "payloadCapacityKg": "five"}),
             ("with a sensor package twice", {**good, "sensorPackages": ["camera", "camera"]}))
    for what, body in cases:
        invalid(world, operator.post(fixtures.DRONES, body), f"registerDrone {what}")
    _, page = fixtures.listed(world, fixtures.DRONES)
    world.equal(page.get("totalItems"), 0, "drones after the rejected registrations")

    craft = fixtures.drone(world, home)
    for what, body in cases:
        invalid(world, operator.put(f"/drones/{craft['id']}", body), f"updateDrone {what}")
    world.equal(fixtures.read(world, f"/drones/{craft['id']}"), craft, "the drone after the rejected updates")


@check
def check_api_validation_fields(world):
    home = fixtures.location(world, "home")
    body = {**without(fixtures.DRONE, "model"), "homeLocation": home, "rangeMetres": -1, "connectorType": "type_z"}
    named(world, world.api("operator").post(fixtures.DRONES, body), ["/model", "/rangeMetres", "/connectorType"],
          "registerDrone with three invalid fields")
    named(world, world.api("operator").get(fixtures.DRONES, size=0, order="sideways"), ["size", "order"],
          "listDrones with two invalid parameters")


@check
def check_api_validation_references(world):
    home = fixtures.location(world, "home")
    nowhere = world.name("no-such-location")
    operator = world.api("operator")
    named(world, operator.post(fixtures.DRONES, {**fixtures.DRONE, "homeLocation": nowhere}), ["/homeLocation"],
          "registerDrone with an unknown home location")
    named(world, operator.post(fixtures.PADS, {"location": nowhere, "connectorType": "type_a"}), ["/location"],
          "registerPad at an unknown location")
    craft = fixtures.drone(world, home)
    change = {**{field: craft[field] for field in fixtures.DRONE}, "homeLocation": nowhere}
    named(world, operator.put(f"/drones/{craft['id']}", change), ["/homeLocation"],
          "updateDrone with an unknown home location")
    world.equal(fixtures.read(world, f"/drones/{craft['id']}"), craft, "the drone after the rejected update")
    _, drones = fixtures.listed(world, fixtures.DRONES)
    _, pads = fixtures.listed(world, fixtures.PADS)
    world.equal((drones.get("totalItems"), pads.get("totalItems")), (1, 0), "drones and pads after the rejections")
