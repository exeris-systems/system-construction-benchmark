"""Checks of lists (SR-QRY-01): DOD-QRY-01 to DOD-QRY-03."""
import fixtures
from core import check


def exactly(world, path, wanted, field, value):
    """The list filtered by `field=value` holds the records `wanted`, each in that state."""
    items, _ = fixtures.listed(world, path, size=100, **{field: value})
    world.equal(sorted(fixtures.ids(items)), sorted(wanted), f"{path} filtered by {field}={value}")
    for item in world.populated(items, f"{path} filtered by {field}={value}"):
        world.equal(item.get(field), value, f"{field} of {item.get('id')} in the filtered list")


@check
def check_api_list_filter(world):
    one, other = fixtures.location(world, "one"), fixtures.location(world, "other")
    lane = fixtures.corridor(world, one, other)
    falling, recovered, resting, working = (fixtures.drone(world, one)["id"] for _ in range(4))
    for craft in (falling, recovered):
        fixtures.frame(world, craft, 1, fixtures.on_corridor(lane), 50)
        fixtures.frame(world, craft, 2, fixtures.on_corridor(lane), 10)
    fixtures.frame(world, recovered, 3, fixtures.on_corridor(lane), 40)
    fixtures.frame(world, working, 1, fixtures.at_location(one), 80)

    window, api = world.window(fixtures.FOLLOW_UP), world.api("operator")

    def incident(craft, status):
        read = lambda: api.get(fixtures.INCIDENTS, drone=craft, status=status).get("items") or []
        found = world.eventually(read, lambda items: len(items) == 1, window)
        world.reached(len(found) == 1, f"one {status} incident for {craft}; last read {found!r}")
        return found[0]["id"]

    opened, closed = incident(falling, "open"), incident(recovered, "closed")
    exactly(world, fixtures.INCIDENTS, [opened], "status", "open")
    exactly(world, fixtures.INCIDENTS, [closed], "status", "closed")

    for craft in (falling, recovered):
        fixtures.settled(world, f"/drones/{craft}", lambda d: d.get("operationalState") == "returning",
                         f"{craft} is returning")
    exactly(world, fixtures.DRONES, [falling, recovered], "operationalState", "returning")
    exactly(world, fixtures.DRONES, [resting, working], "operationalState", "idle")

    plan = {"type": "delivery", "drone": working, "origin": one, "endLocation": other, "route": [lane],
            "payloadKg": 1}
    dispatcher = world.api("dispatcher")
    kept, dropped = (fixtures.made(world, dispatcher.post(fixtures.MISSIONS, plan), "createMission")["id"]
                     for _ in range(2))
    aborted = dispatcher.post(f"/missions/{dropped}/abort")
    world.reached((aborted.status, aborted.get("status")) == (200, "aborted"), "the second mission is aborted")
    exactly(world, fixtures.MISSIONS, [kept], "status", "pending_approval")
    exactly(world, fixtures.MISSIONS, [dropped], "status", "aborted")


@check
def check_api_list_sort(world):
    home = fixtures.location(world, "home")
    models = ["Bravo", "Alpha", "Bravo", "Charlie", "Alpha"]
    model_of = {fixtures.drone(world, home, model=model)["id"]: model for model in models}

    def order(**query):
        items, _ = fixtures.listed(world, fixtures.DRONES, size=100, **query)
        world.equal(sorted(fixtures.ids(items)), sorted(model_of), f"the records listed with {query}")
        return fixtures.ids(items)

    # Identifiers are opaque, so their order is the one the system lists them in by id.
    by_id = order(sort="id", order="asc")
    rank = {identifier: place for place, identifier in enumerate(by_id)}
    world.equal(order(), by_id, "the default order, which is by id ascending")
    world.equal(order(sort="id", order="desc"), by_id[::-1], "sort=id order=desc")

    ascending = order(sort="model", order="asc")
    world.equal(ascending, sorted(by_id, key=lambda i: (model_of[i], rank[i])),
                "sort=model order=asc, records of one model by id")
    descending = order(sort="model", order="desc")
    world.equal([model_of[i] for i in descending], sorted(models, reverse=True), "models with sort=model order=desc")
    for model in sorted(set(models)):
        tied = [rank[i] for i in descending if model_of[i] == model]
        world.expect(tied in (sorted(tied), sorted(tied, reverse=True)),
                     f"records of model {model} are ordered by id with order=desc; got ranks {tied}")


@check
def check_api_list_paging(world):
    home = fixtures.location(world, "home")
    registered = [fixtures.drone(world, home)["id"] for _ in range(7)]
    seen = []
    for page, expected in ((1, 3), (2, 3), (3, 1), (4, 0)):
        items, body = fixtures.listed(world, fixtures.DRONES, page=page, size=3)
        world.equal(len(items), expected, f"records on page {page} of 7 records by 3")
        world.equal((body.get("page"), body.get("size"), body.get("totalItems")), (page, 3, 7),
                    f"page, size and totalItems on page {page}")
        seen += fixtures.ids(items)
    world.equal(sorted(seen), sorted(registered), "the records of all pages together, each once")
    idle, _ = fixtures.listed(world, fixtures.DRONES, page=2, size=5, operationalState="idle")
    first, _ = fixtures.listed(world, fixtures.DRONES, page=1, size=5, operationalState="idle")
    world.equal(sorted(fixtures.ids(first + idle)), sorted(registered), "the pages of the filtered list")
