"""Tests of the oracle's core, its run, and the checks of registration, lists and validation.

No implementation of the contract exists when a check is written (program plan §4.1), so a check is
tested on recorded answers: a stand-in replays, in order, the answers a system would give. One
recording per check is what the contract requires, and the check must pass on it; one recording per
mutant of the gate differs from it by the mutant's defect, and the check must fail on it.
"""
import io
import json
import sys
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "harness" / "actors"))
import yaml  # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding  # noqa: E402

import common  # noqa: E402
import core  # noqa: E402
import fixtures  # noqa: E402
import run  # noqa: E402
from event_sink import EventSink  # noqa: E402
from simulator import Simulator  # noqa: E402

GATES = {gate["oracle_check"]: gate for gate in run.load("dod.yaml")["gates"]}


def step(method, target, status, body=None, **options):
    return {"method": method, "target": target, "status": status, "body": body, **options}


class Replay(common.Program):
    """Answers each request with the next recorded answer and notes every request out of turn."""

    def __init__(self, steps):
        self._steps, self._lock, self._used = list(steps), threading.Lock(), False
        self.errors, self.sink = [], None
        super().__init__("replay", self._serve, self._serve)

    def left(self):
        with self._lock:
            return [s for s in self._steps if not (s.get("repeat") and self._used and s is self._steps[0])]

    def _serve(self, method, path, query, _headers, _raw):
        target = path + ("?" + "&".join(f"{k}={v}" for k, v in query.items()) if query else "")
        with self._lock:
            if self._steps and self._steps[0].get("repeat") and self._used and not self._fits(target, method):
                self._steps.pop(0)
                self._used = False
            if not self._steps or not self._fits(target, method):
                expected = f"{self._steps[0]['method']} {self._steps[0]['target']}" if self._steps else "nothing"
                self.errors.append(f"got {method} {target}, the recording has {expected}")
                return 599, {"error": self.errors[-1]}
            current = self._steps[0]
            self._used = True
            if not current.get("repeat"):
                self._steps.pop(0)
                self._used = False
        for event in current.get("events", ()):
            common.request("POST", f"http://127.0.0.1:{self.sink.service_port}/events", event)
        return current["status"], current["body"]

    def _fits(self, target, method):
        return (self._steps[0]["method"], self._steps[0]["target"]) == (method, target)


class Stage:
    """A recording, the simulator and the event sink, and what a check's world needs of a run."""

    run_id = "t"

    def __init__(self, steps):
        self.replay = Replay(steps).start()
        self.system_url = f"http://127.0.0.1:{self.replay.service_port}"
        self.simulator = Simulator(self.system_url).start()
        self.sink = EventSink(self.system_url).start()
        self.replay.sink = self.sink
        self.simulator_control = f"http://127.0.0.1:{self.simulator.control_port}"
        self.sink_control = f"http://127.0.0.1:{self.sink.control_port}"
        self.signer, self.parameters = SIGNER, run.load("system-requirements.yaml")["parameters"]

    def sink_reads(self, tenant):
        core.exchange("PUT", self.sink_control + "/tokens", {"tokens": {tenant: "read"}})

    def stop(self):
        for program in (self.simulator, self.sink, self.replay):
            program.stop()


SIGNER = core.Signer()


def judged(name, steps):
    stage = Stage(steps)
    try:
        world = core.World(GATES[name]["id"], stage, window_scale=0.01, poll_s=0.005)
        return core.judge(core.CHECKS[name], world), stage.replay
    finally:
        stage.stop()


def tenant(name):
    return f"t-{GATES[name]['id'].lower()}-0"


# --- recorded answers
def page(items, number=1, size=20, total=None):
    return {"items": items, "page": number, "size": size, "totalItems": len(items) if total is None else total}


def location(identifier):
    return step("POST", "/locations", 201, {"id": identifier, "name": identifier, "takeOffSlots": 2, "landingSlots": 2})


def drone(name, identifier="D1", home="L1", **fields):
    return {**fixtures.DRONE, "id": identifier, "stateVersion": 1, "tenant": tenant(name), "homeLocation": home,
            "operationalState": "idle", "connectivity": "lost", "takenOver": False, **fields}


def pad(name, identifier="P1", place="L1", **fields):
    return {"id": identifier, "stateVersion": 1, "tenant": tenant(name), "location": place,
            "connectorType": "type_a", "decommissioned": False, **fields}


def request(status, **fields):
    return {"id": "CR1", "stateVersion": 1, "drone": "D1", "origin": "operator", "priority": "normal",
            "status": status, "acceptedAt": "2026-01-01T00:00:00Z", **fields}


FRAME = step("POST", "/telemetry", 200, {"outcome": "current"})
REJECTED = {"code": "domain_state_violation"}


def invalid(*fields):
    return {"code": "validation_error", "fields": [{"field": f, "reason": "invalid"} for f in fields]}


def charging(name):
    """The answers up to a drone that charges at its pad, and that drone."""
    craft = drone(name, operationalState="charging", connectivity="online", batteryPct=50, stateVersion=3,
                  position={"kind": "docked", "pad": "P1", "location": "L1"})
    return [location("L1"), step("POST", "/pads", 201, pad(name)), step("POST", "/drones", 201, drone(name)), FRAME,
            step("POST", "/drones/D1/charge-requests", 200, request("charging", pad="P1")),
            step("GET", "/drones/D1", 200, craft)], craft


def drone_registration(name, mutant=None):
    read = drone(name)
    if mutant == "M-20":
        del read["sensorPackages"]
    return [location("L1"), step("POST", "/drones", 201, drone(name)), step("GET", "/drones/D1", 200, read)]


def pad_registration(name, mutant=None):
    stored = pad(name, connectorType="type_b")
    read = {**stored, "connectorType": "type_a"} if mutant == "M-21" else stored
    return [location("L1"), step("POST", "/pads", 201, stored), step("GET", "/pads/P1", 200, read)]


def new_drone_state(name, mutant=None):
    craft = drone(name, connectivity="online") if mutant == "M-22" else drone(name)
    return [location("L1"), step("POST", "/drones", 201, craft), step("GET", "/drones/D1", 200, craft),
            step("GET", "/incidents?drone=D1", 200, page([]))]


def drone_update_guard(name, mutant=None):
    steps, craft = charging(name)
    if mutant == "M-23":
        return steps + [step("PUT", "/drones/D1", 200, {**craft, "model": "Kestrel 5"})]
    return steps + [step("PUT", "/drones/D1", 409, REJECTED), step("GET", "/drones/D1", 200, craft)]


def drone_decommission_guard(name, mutant=None):
    craft = drone(name, operationalState="returning", connectivity="online", batteryPct=60, stateVersion=3,
                  position={"kind": "at_location", "location": "L1"}, returnReason="charging", returnTarget="P1")
    steps = [location("L1"), location("L2"), step("POST", "/pads", 201, pad(name, place="L2")),
             step("POST", "/drones", 201, drone(name)), FRAME,
             step("POST", "/drones/D1/charge-requests", 200, request("pad_reserved", pad="P1")),
             step("GET", "/drones/D1", 200, craft)]
    if mutant == "M-24":
        return steps + [step("POST", "/drones/D1/decommission", 200, {**craft, "operationalState": "decommissioned"})]
    return steps + [step("POST", "/drones/D1/decommission", 409, REJECTED), step("GET", "/drones/D1", 200, craft)]


def pad_guard(name, mutant=None):
    steps, _ = charging(name)
    held = pad(name, assignedDrone="D1", stateVersion=2)
    steps += [step("GET", "/pads/P1", 200, held), step("PUT", "/pads/P1", 409, REJECTED)]
    if mutant == "M-25":
        return steps + [step("POST", "/pads/P1/decommission", 200, {**held, "decommissioned": True})]
    return steps + [step("POST", "/pads/P1/decommission", 409, REJECTED), step("GET", "/pads/P1", 200, held)]


def decommission_cancels_charge(name, mutant=None):
    idle = drone(name, connectivity="online", batteryPct=60, stateVersion=2,
                 position={"kind": "at_location", "location": "L1"})
    gone = {**idle, "operationalState": "decommissioned", "stateVersion": 3}
    cancelled = request("cancelled", stateVersion=3)
    held = pad(name, assignedDrone="D1", stateVersion=2)

    def event(identifier, kind, entity, entity_id, state):
        return {"eventId": identifier, "type": kind, "tenant": tenant(name), "correlationId": "c-1",
                "entity": entity, "entityId": entity_id, "stateVersion": 3,
                "occurredAt": "2026-01-01T00:00:01Z", "state": state}

    events = [event("e-1", "charge_request.cancelled", "charge_request", "CR1", cancelled),
              event("e-2", "drone.decommissioned", "drone", "D1", gone)]
    after = held if mutant == "M-26" else pad(name, stateVersion=3)
    return [location("L1"), step("POST", "/pads", 201, pad(name)), step("POST", "/drones", 201, drone(name)), FRAME,
            step("POST", "/drones/D1/charge-requests", 200, request("pad_reserved", pad="P1")),
            step("GET", "/charge-requests/CR1", 200, request("pad_reserved", pad="P1")),
            step("GET", "/pads/P1", 200, held), step("GET", "/drones/D1", 200, idle),
            step("POST", "/drones/D1/decommission", 200, gone, events=events),
            step("GET", "/charge-requests/CR1", 200, cancelled), step("GET", "/drones/D1", 200, gone),
            step("GET", "/charge-requests/CR1", 200, cancelled),
            step("GET", "/pads/P1", 200, after, repeat=mutant == "M-26")]


def list_filter(name, mutant=None):
    def incident(identifier, craft, status):
        return {"id": identifier, "stateVersion": 1, "tenant": tenant(name), "drone": craft,
                "kind": "critical_battery", "severity": "critical", "status": status,
                "openedAt": "2026-01-01T00:00:00Z"}

    def mission(identifier, status):
        return {"id": identifier, "stateVersion": 1, "tenant": tenant(name), "type": "delivery", "drone": "D4",
                "origin": "L1", "endLocation": "L2", "route": ["C1"], "payloadKg": 1, "status": status}

    opened, closed = incident("I1", "D1", "open"), incident("I2", "D2", "closed")
    crafts = {i: drone(name, i) for i in ("D1", "D2", "D3", "D4")}
    for craft in ("D1", "D2"):
        crafts[craft] = drone(name, craft, operationalState="returning", connectivity="online", batteryPct=10)
    steps = [location("L1"), location("L2"),
             step("POST", "/corridors", 201, {"id": "C1", "endpoints": ["L1", "L2"], "lengthMetres": 1000})]
    steps += [step("POST", "/drones", 201, drone(name, i)) for i in crafts] + [FRAME] * 6
    steps += [step("GET", "/incidents?drone=D1&status=open", 200, page([opened])),
              step("GET", "/incidents?drone=D2&status=closed", 200, page([closed])),
              step("GET", "/incidents?size=100&status=open", 200,
                   page([opened, closed] if mutant == "M-27" else [opened], size=100)),
              step("GET", "/incidents?size=100&status=closed", 200, page([closed], size=100)),
              step("GET", "/drones/D1", 200, crafts["D1"]), step("GET", "/drones/D2", 200, crafts["D2"]),
              step("GET", "/drones?size=100&operationalState=returning", 200,
                   page([crafts["D1"], crafts["D2"]], size=100)),
              step("GET", "/drones?size=100&operationalState=idle", 200, page([crafts["D3"], crafts["D4"]], size=100)),
              step("POST", "/missions", 201, mission("M1", "pending_approval")),
              step("POST", "/missions", 201, mission("M2", "pending_approval")),
              step("POST", "/missions/M2/abort", 200, mission("M2", "aborted")),
              step("GET", "/missions?size=100&status=pending_approval", 200,
                   page([mission("M1", "pending_approval")], size=100)),
              step("GET", "/missions?size=100&status=aborted", 200, page([mission("M2", "aborted")], size=100))]
    return steps


def list_sort(name, mutant=None):
    models = ["Bravo", "Alpha", "Bravo", "Charlie", "Alpha"]
    crafts = {f"D{n}": drone(name, f"D{n}", model=model) for n, model in enumerate(models, 1)}

    def listing(query, order):
        return step("GET", "/drones?size=100" + query, 200, page([crafts[i] for i in order.split()], size=100))

    by_id = "D1 D2 D3 D4 D5"
    return [location("L1")] + [step("POST", "/drones", 201, craft) for craft in crafts.values()] + [
        listing("&sort=id&order=asc", by_id), listing("", by_id),
        listing("&sort=id&order=desc", by_id if mutant == "M-28" else "D5 D4 D3 D2 D1"),
        listing("&sort=model&order=asc", "D2 D5 D1 D3 D4"),
        listing("&sort=model&order=desc", "D4 D3 D1 D5 D2" if mutant != "ties" else "D4 D1 D3 D5 D2")]


def list_paging(name, mutant=None):
    crafts = [drone(name, f"D{n}") for n in range(1, 8)]
    second = crafts[4:6] if mutant == "M-09" else crafts[3:6]
    return [location("L1")] + [step("POST", "/drones", 201, craft) for craft in crafts] + [
        step("GET", "/drones?page=1&size=3", 200, page(crafts[:3], 1, 3, 7)),
        step("GET", "/drones?page=2&size=3", 200, page(second, 2, 3, 7)),
        step("GET", "/drones?page=3&size=3", 200, page(crafts[6:], 3, 3, 7)),
        step("GET", "/drones?page=4&size=3", 200, page([], 4, 3, 7)),
        step("GET", "/drones?page=2&size=5&operationalState=idle", 200, page(crafts[5:], 2, 5, 7)),
        step("GET", "/drones?page=1&size=5&operationalState=idle", 200, page(crafts[:5], 1, 5, 7))]


def validation_rejects(name, mutant=None):
    refusal = step("POST", "/drones", 400, invalid("/model"))
    first = step("POST", "/drones", 201, drone(name)) if mutant == "M-08" else refusal
    return [location("L1"), first] + [refusal] * 4 + [
        step("GET", "/drones", 200, page([])), step("POST", "/drones", 201, drone(name))] + [
        step("PUT", "/drones/D1", 400, invalid("/model"))] * 5 + [step("GET", "/drones/D1", 200, drone(name))]


def validation_fields(name, mutant=None):
    fields = ["/model"] if mutant == "M-29" else ["/model", "/rangeMetres", "/connectorType"]
    return [location("L1"), step("POST", "/drones", 400, invalid(*fields)),
            step("GET", "/drones?size=0&order=sideways", 400, invalid("size", "order"))]


def validation_references(name, mutant=None):
    first = (step("POST", "/drones", 201, drone(name, home="nowhere")) if mutant == "M-30"
             else step("POST", "/drones", 400, invalid("/homeLocation")))
    return [location("L1"), first, step("POST", "/pads", 400, invalid("/location")),
            step("POST", "/drones", 201, drone(name)), step("PUT", "/drones/D1", 400, invalid("/homeLocation")),
            step("GET", "/drones/D1", 200, drone(name)), step("GET", "/drones", 200, page([drone(name)])),
            step("GET", "/pads", 200, page([]))]


RECORDINGS = {
    "check_api_drone_registration": drone_registration,
    "check_api_pad_registration": pad_registration,
    "check_api_new_drone_state": new_drone_state,
    "check_api_drone_update_guard": drone_update_guard,
    "check_api_drone_decommission_guard": drone_decommission_guard,
    "check_api_pad_guard": pad_guard,
    "check_api_decommission_cancels_charge": decommission_cancels_charge,
    "check_api_list_filter": list_filter,
    "check_api_list_sort": list_sort,
    "check_api_list_paging": list_paging,
    "check_api_validation_rejects": validation_rejects,
    "check_api_validation_fields": validation_fields,
    "check_api_validation_references": validation_references,
}


class Checks(unittest.TestCase):
    def test_every_check_is_the_check_of_a_gate_and_has_a_recording(self):
        self.assertEqual(set(core.CHECKS), set(RECORDINGS))
        self.assertLessEqual(set(core.CHECKS), set(GATES))

    def test_a_check_passes_on_the_answers_the_contract_requires(self):
        for name, recording in RECORDINGS.items():
            with self.subTest(check=name):
                result, replay = judged(name, recording(name))
                self.assertEqual((result["verdict"], result["reason"]), (core.PASS, None))
                self.assertEqual((replay.errors, replay.left()), ([], []))
                self.assertGreater(result["expectations"], 0)

    def test_a_check_fails_on_every_mutant_of_its_gate(self):
        for name, recording in RECORDINGS.items():
            for mutant in GATES[name]["mutation_tests"]:
                with self.subTest(check=name, mutant=mutant):
                    result, replay = judged(name, recording(name, mutant))
                    self.assertEqual(result["verdict"], core.FAIL, result["reason"])
                    self.assertNotIn("precondition", result["reason"])
                    self.assertEqual(replay.errors, [])

    def test_records_of_one_model_may_be_listed_in_either_order_of_id_when_descending(self):
        name = "check_api_list_sort"
        self.assertEqual(judged(name, list_sort(name, "ties"))[0]["verdict"], core.PASS)

    def test_a_state_the_check_needs_and_never_reaches_fails_as_a_precondition(self):
        name = "check_api_drone_update_guard"
        steps, craft = charging(name)
        steps[-1] = step("GET", "/drones/D1", 200, {**craft, "operationalState": "idle"}, repeat=True)
        result, _ = judged(name, steps)
        self.assertEqual(result["verdict"], core.FAIL)
        self.assertTrue(result["reason"].startswith("precondition not reached: the drone is charging"))

    def test_a_filtered_list_without_its_records_fails(self):
        name = "check_api_list_filter"
        steps = list_filter(name)
        index = next(i for i, s in enumerate(steps) if s["target"] == "/incidents?size=100&status=open")
        steps[index] = step("GET", "/incidents?size=100&status=open", 200, page([], size=100))
        result, _ = judged(name, steps)
        self.assertEqual(result["verdict"], core.FAIL)


class Core(unittest.TestCase):
    def world(self, steps=()):
        stage = Stage(steps)
        self.addCleanup(stage.stop)
        return core.World("DOD-REG-01", stage, window_scale=0.01, poll_s=0.005), stage

    def test_a_check_that_states_no_expectation_is_unknown(self):
        world, _ = self.world()
        result = core.judge(lambda w: None, world)
        self.assertEqual((result["verdict"], result["reason"]), (core.UNKNOWN, "the check stated no expectation"))

    def test_an_expectation_over_nothing_is_unknown(self):
        world, _ = self.world()
        result = core.judge(lambda w: [w.expect(True, "x") for _ in w.populated([], "the list")], world)
        self.assertEqual((result["verdict"], result["reason"]), (core.UNKNOWN, "nothing to judge: the list is empty"))

    def test_no_answer_and_a_defect_of_the_check_are_unknown(self):
        world, stage = self.world()
        stage.replay.stop()
        silent = core.judge(lambda w: w.api("operator").get("/drones"), world)
        self.assertEqual(silent["verdict"], core.UNKNOWN)
        self.assertIn("no answer to GET", silent["reason"])
        broken = core.judge(lambda w: 1 / 0, world)
        self.assertEqual(broken["verdict"], core.UNKNOWN)
        self.assertIn("defect of the check", broken["reason"])

    def test_an_exchange_is_kept_as_evidence_with_its_caller(self):
        world, _ = self.world([step("GET", "/drones?size=1", 200, page([]))])
        world.api("dispatcher").get("/drones", size=1)
        kept = world.evidence[-1]
        self.assertEqual((kept["kind"], kept["role"], kept["tenant"], kept["method"], kept["path"], kept["status"]),
                         ("http", "dispatcher", "t-dod-reg-01-0", "GET", "/drones?size=1", 200))
        self.assertNotIn("Bearer", json.dumps(world.evidence))

    def test_a_token_carries_the_claims_of_its_role_and_verifies_with_the_public_key(self):
        signer = core.Signer()
        token = signer.token("operator", "tenant-a")
        head, body, signature = (core.base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))
                                 for part in token.split("."))
        claims = json.loads(body)
        self.assertEqual((json.loads(head)["alg"], claims["role"], claims["tenant"], claims["sub"]),
                         ("RS256", "operator", "tenant-a", "operator-of-tenant-a"))
        public = serialization.load_pem_public_key(signer.public_pem().encode())
        public.verify(signature, token.rsplit(".", 1)[0].encode(), padding.PKCS1v15(), hashes.SHA256())
        administrator = json.loads(core.base64.urlsafe_b64decode(
            signer.token("platform_administrator").split(".")[1] + "=="))
        self.assertNotIn("tenant", administrator)

    def test_each_world_has_its_own_tenant_and_keys(self):
        world, stage = self.world()
        other = core.World("DOD-REG-02", stage)
        self.assertNotEqual(world.tenant, other.tenant)
        self.assertEqual([world.key(), world.key()], ["t-dod-reg-01-0-k1", "t-dod-reg-01-0-k2"])
        self.assertNotEqual(world.other_tenant(1), world.tenant)


class Runs(unittest.TestCase):
    def description(self, stage, **more):
        return {"run_id": "t", "system": {"url": stage.system_url, "port": 8080, "ready_within_s": 1,
                                          "commands": {name: ["true"] for name in run.COMMANDS}},
                "simulator": {"control": stage.simulator_control, "drone_command_url": "http://s/drone-commands",
                              "charge_service_url": "http://s/charge-service"},
                "sink": {"control": stage.sink_control, "url": "http://k/events"}, **more}

    def test_a_run_judges_the_selected_gates_and_reports_each_verdict(self):
        name = "check_api_drone_registration"
        stage = Stage([step("GET", "/openapi.json", 200, {})] + drone_registration(name))
        self.addCleanup(stage.stop)
        document = run.execute(self.description(
            stage, gates=["DOD-REG-01", "DOD-TEN-01", "DOD-SAGA-01"], unreachable={"DOD-SAGA-01": "outside"}))
        self.assertEqual([(r["gate"], r["verdict"]) for r in document["results"]],
                         [("DOD-REG-01", core.PASS), ("DOD-TEN-01", core.UNKNOWN),
                          ("DOD-SAGA-01", core.UNREACHABLE)])
        self.assertEqual(document["gates"], {core.PASS: 1, core.FAIL: 0, core.UNKNOWN: 1, core.UNREACHABLE: 1})
        self.assertEqual(document["results"][1]["reason"], "the oracle has no check for this gate yet")
        self.assertEqual(document["actors"]["simulator"]["component"], "simulator")
        self.assertEqual(document["oracle"]["sourceSha256"], run.source_hash())

    def test_a_run_does_not_take_place_when_it_cannot(self):
        stage = Stage([])
        self.addCleanup(stage.stop)
        cases = (({"run_id": "Not Valid"}, "run_id"), ({"gates": ["DOD-NONE-01"]}, "not gates"),
                 ({"system": {"url": "http://127.0.0.1:1", "port": 1, "ready_within_s": 0,
                              "commands": {name: ["true"] for name in run.COMMANDS}}}, "did not serve"),
                 ({"system": {"url": stage.system_url, "port": 1, "commands": {"start": "x"}}}, "list of arguments"))
        for change, reason in cases:
            with self.subTest(reason=reason):
                steps = [step("GET", "/openapi.json", 200, {})]
                other = Stage(steps)
                self.addCleanup(other.stop)
                description = {**self.description(other), **change}
                with self.assertRaises(run.RunError) as refused:
                    run.execute(description)
                self.assertIn(reason, str(refused.exception))

    def test_a_command_that_fails_stops_the_run(self):
        stage = Stage([])
        self.addCleanup(stage.stop)
        description = self.description(stage)
        description["system"]["commands"]["reset"] = ["false"]
        with self.assertRaises(run.RunError) as refused:
            run.execute(description)
        self.assertIn("command reset exited 1", str(refused.exception))

    def test_a_stop_that_fails_is_reported_beside_the_verdicts(self):
        name = "check_api_drone_registration"
        stage = Stage([step("GET", "/openapi.json", 200, {})] + drone_registration(name))
        self.addCleanup(stage.stop)
        description = self.description(stage, gates=["DOD-REG-01"])
        description["system"]["commands"]["stop"] = ["false"]
        document = run.execute(description)
        self.assertEqual([r["verdict"] for r in document["results"]], [core.PASS])
        self.assertIn("command stop exited 1", document["stopError"])

    def test_a_control_port_that_answers_nonsense_makes_the_gate_unknown(self):
        nonsense = common.Program("nonsense", lambda *_: (200, {"notJson": "x"}), lambda *_: (200, {"x": 1})).start()
        self.addCleanup(nonsense.stop)
        stage = Stage([step("GET", "/openapi.json", 200, {})])
        self.addCleanup(stage.stop)
        description = self.description(stage, gates=["DOD-REG-01"])
        shared = run.Run(description, core.Signer())
        shared.sink_control = f"http://127.0.0.1:{nonsense.control_port}"
        shared.sink_reads = lambda tenant: None
        gates = [g for g in run.load("dod.yaml")["gates"] if g["id"] == "DOD-REG-01"]
        result = list(run.results(description, shared, gates))[0]
        self.assertEqual(result["verdict"], core.UNKNOWN)
        self.assertIn("on a control port answered 200 without deliveries", result["reason"])

    def test_the_command_line_reads_the_description_and_exits_two_when_it_is_none(self):
        kept, sys.stdin = sys.stdin, io.StringIO("- not a mapping\n")
        self.addCleanup(setattr, sys, "stdin", kept)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(run.main(), 2)
        self.assertIn("the run did not take place", errors.getvalue())

    def test_the_commands_are_given_the_process_configuration(self):
        seen = {}
        system = run.System({"url": "http://x", "commands": {name: ["true"] for name in run.COMMANDS}},
                            {"FLEET_HTTP_PORT": "8080"})
        seen.update(system._environment)
        self.assertEqual(seen["FLEET_HTTP_PORT"], "8080")
        self.assertEqual(set(yaml.safe_load((run.CONTRACT / "external-api.yaml").read_text())["x-process-configuration"]),
                         {"FLEET_HTTP_PORT", "FLEET_TOKEN_PUBLIC_KEY", "FLEET_DRONE_COMMAND_URL",
                          "FLEET_CHARGE_SERVICE_URL", "FLEET_EVENT_SINK_URL"})


if __name__ == "__main__":
    unittest.main()
