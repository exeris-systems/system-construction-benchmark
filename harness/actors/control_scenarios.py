"""Control scenarios of the simulator and the event sink.

    python3 -I harness/actors/control_scenarios.py

They run the two programs against a stand-in for the system that has no behaviour of its own: it
records what it receives, answers a read with the state version it was given, and delivers the
events it is told to deliver. Nothing a scenario observes comes from an implementation, so the
result is the same whatever system a run later puts in the stand-in's place; a scenario that fails
is a defect of the instrument. Prints one line of JSON, scenario by scenario, and exits non-zero
when any failed.
"""
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from event_sink import EventSink  # noqa: E402
from simulator import Simulator  # noqa: E402


class StandIn(common.Program):
    """Stands where the system would: records requests and answers reads from a table."""

    def __init__(self):
        self.requests = common.Record()
        self.versions = {}
        self.delivered = threading.Event()
        super().__init__("stand-in", self._serve, self._serve)

    def _serve(self, method, path, _query, headers, raw):
        headers = common.lower(headers)
        self.requests.add({"method": method, "path": path, "body": common.parsed(raw),
                           "authorization": headers.get("authorization"),
                           "deliveryAnswered": self.delivered.is_set()})
        if method == "GET":
            if path not in self.versions:
                return 404, {"code": "not_found"}
            return 200, {"stateVersion": self.versions[path]}
        return 200, {}

    def deliver(self, sink, event):
        """Delivers one event as the system would, and notes when the sink has answered."""
        self.delivered.clear()
        answer = common.request("POST", f"http://127.0.0.1:{sink.service_port}/events", event, JSON)
        self.delivered.set()
        return answer


JSON = {"Content-Type": "application/json"}
CALLS = "/calls"
RULES = "/rules"
TELEMETRY = "/telemetry"
BEARER = "Bearer t-1"
TOKENS = "/tokens"
DELIVERIES = "/deliveries"


class Stage:
    def __init__(self):
        self.system = StandIn().start()
        url = f"http://127.0.0.1:{self.system.service_port}"
        self.simulator = Simulator(url).start()
        self.sink = EventSink(url).start()

    def stop(self):
        for program in (self.simulator, self.sink, self.system):
            program.stop()

    def control(self, program, method, path, body=None):
        url = f"http://127.0.0.1:{program.control_port}{path}"
        return common.request(method, url, None if method == "GET" else body or {}, JSON)

    def call(self, path, body, headers=None):
        url = f"http://127.0.0.1:{self.simulator.service_port}{path}"
        return common.request("POST", url, body, {**JSON, **(headers or {})})


def expect(actual, expected, what):
    if actual != expected:
        raise AssertionError(f"{what}: expected {expected!r}, got {actual!r}")


def calls_are_recorded_in_order(stage):
    keys = {"Idempotency-Key": "k-1", "X-Correlation-Id": "c-1"}
    expect(stage.call("/drone-commands/drones/d-1/dispatch", {"missionId": "m-1"}, keys)["status"], 204, "dispatch")
    expect(stage.call("/charge-service/charges/start", {"padId": "p-1"}, keys)["status"], 204, "start")
    expect(stage.call("/drone-commands/drones/d-1/land", {}, keys)["status"], 404, "unknown path")
    calls = stage.control(stage.simulator, "GET", CALLS)["body"]["calls"]
    expect([(c["seq"], c["operation"], c["droneId"], c["answered"]) for c in calls],
           [(1, "dispatchDrone", "d-1", 204), (2, "startCharge", None, 204), (3, None, None, 404)], "calls")
    expect((calls[0]["idempotencyKey"], calls[0]["correlationId"], calls[0]["body"]),
           ("k-1", "c-1", {"missionId": "m-1"}), "first call")
    expect([c["seq"] for c in stage.control(stage.simulator, "GET", "/calls?after=2")["body"]["calls"]], [3], "after")


def answers_follow_the_rules(stage):
    rules = [{"match": {"operation": "returnDrone"}, "status": 503, "times": 2},
             {"match": {"droneId": "d-2"}, "status": None}]
    expect(stage.control(stage.simulator, "PUT", RULES, {"rules": rules})["status"], 204, "rules")
    path = "/drone-commands/drones/d-1/return"
    expect([stage.call(path, {})["status"] for _ in range(3)], [503, 503, 204], "return")
    expect(stage.call("/drone-commands/drones/d-2/dispatch", {})["status"], None, "no answer")
    expect(stage.call("/drone-commands/drones/d-2/dispatch", {})["status"], 204, "rule used up")
    calls = stage.control(stage.simulator, "GET", CALLS)["body"]["calls"]
    expect([c["answered"] for c in calls], [503, 503, 204, None, 204], "recorded answers")
    expect(stage.control(stage.simulator, "PUT", RULES, {"rules": [{"times": 1}]})["status"], 400, "bad rule")


def sends_arrive_as_scripted(stage):
    frame = {"droneId": "d-1", "session": 1}
    sends = [{"operation": "reportTelemetry", "token": "t-1", "body": {**frame, "sequence": 2}},
             {"operation": "reportTelemetry", "token": "t-1", "body": {**frame, "sequence": 1}},
             {"operation": "reportTelemetry", "token": "t-1", "body": {**frame, "sequence": 2}},
             {"operation": "reportArrival", "token": None, "body": {"eventId": "e-1"}}]
    sent = stage.control(stage.simulator, "POST", "/send", {"sends": sends})["body"]["sent"]
    expect([s["answer"]["status"] for s in sent], [200, 200, 200, 200], "answers")
    got = stage.system.requests.after()
    expect([(r["path"], r["body"].get("sequence"), r["authorization"]) for r in got],
           [(TELEMETRY, 2, BEARER), (TELEMETRY, 1, BEARER),
            (TELEMETRY, 2, BEARER), ("/external-events/arrival", None, None)], "received")
    expect("token" in json.dumps(stage.control(stage.simulator, "GET", "/sent")["body"]), False, "token kept")
    expect(stage.control(stage.simulator, "POST", "/send", {"sends": [{"operation": "getDrone"}]})["status"],
           400, "unknown operation")


def the_sink_reads_before_it_answers(stage):
    stage.system.versions["/missions/m-1"] = 7
    stage.control(stage.sink, "PUT", TOKENS, {"tokens": {"tenant-a": "read-a"}})
    event = {"eventId": "e-1", "type": "mission.dispatched", "tenant": "tenant-a",
             "entity": "mission", "entityId": "m-1", "stateVersion": 7}
    expect(stage.system.deliver(stage.sink, event)["status"], 204, "delivery")
    read = stage.system.requests.after()[0]
    expect((read["method"], read["path"], read["authorization"], read["deliveryAnswered"]),
           ("GET", "/missions/m-1", "Bearer read-a", False), "read")
    delivery = stage.control(stage.sink, "GET", DELIVERIES)["body"]["deliveries"][0]
    expect((delivery["stateVersion"], delivery["read"]["status"], delivery["read"]["stateVersion"],
            delivery["duplicate"]), (7, 200, 7, False), "delivery")
    expect("read-a" in json.dumps(delivery), False, "token kept")


def a_state_not_yet_readable_is_recorded(stage):
    stage.control(stage.sink, "PUT", TOKENS, {"tokens": {"tenant-a": "read-a"}})
    stage.system.versions["/drones/d-1"] = 3
    event = {"eventId": "e-2", "tenant": "tenant-a", "entity": "drone", "entityId": "d-1", "stateVersion": 4}
    stage.system.deliver(stage.sink, event)
    stage.system.deliver(stage.sink, {**event, "eventId": "e-3", "entity": "incident", "entityId": "i/9"})
    first, second = stage.control(stage.sink, "GET", DELIVERIES)["body"]["deliveries"]
    expect((first["stateVersion"], first["read"]["stateVersion"]), (4, 3), "stale read")
    expect((second["read"]["status"], second["read"]["path"]), (404, "/incidents/i%2F9"), "missing entity")


def duplicates_and_unreadable_events_are_recorded(stage):
    event = {"eventId": "e-4", "tenant": "tenant-b", "entity": "drone", "entityId": "d-1", "stateVersion": 1}
    stage.control(stage.sink, "PUT", RULES, {"rules": [{"match": {"eventId": "e-4"}, "status": 500}]})
    expect([stage.system.deliver(stage.sink, event)["status"] for _ in range(2)], [500, 204], "answers")
    expect(stage.system.deliver(stage.sink, {"eventId": "e-5"})["status"], 204, "bare event")
    deliveries = stage.control(stage.sink, "GET", DELIVERIES)["body"]["deliveries"]
    expect([(d["eventId"], d["duplicate"], d["answered"]) for d in deliveries],
           [("e-4", False, 500), ("e-4", True, 204), ("e-5", False, 204)], "deliveries")
    expect([d["read"].get("skipped") for d in deliveries],
           ["no token for the event's tenant"] * 2 + ["the event names no entity that can be read"], "reads")
    expect(stage.system.requests.after(), [], "requests to the system")


def what_is_no_event_is_recorded_all_the_same(stage):
    odd = [{"stateVersion": 1}, {"stateVersion": 1}, {"eventId": ["e"], "tenant": {"a": 1}, "entity": 5},
           [1, 2], "text"]
    expect([stage.system.deliver(stage.sink, body)["status"] for body in odd], [204] * 5, "answers")
    deliveries = stage.control(stage.sink, "GET", DELIVERIES)["body"]["deliveries"]
    expect([(d["eventId"], d["duplicate"], d["event"]) for d in deliveries],
           [(None, False, body) for body in odd], "deliveries")


def reset_forgets_everything(stage):
    stage.call("/charge-service/charges/stop", {})
    stage.control(stage.simulator, "PUT", RULES, {"rules": [{"status": 500, "times": 9}]})
    stage.control(stage.sink, "PUT", TOKENS, {"tokens": {"tenant-a": "read-a"}})
    stage.system.deliver(stage.sink, {"eventId": "e-6"})
    for program in (stage.simulator, stage.sink):
        expect(stage.control(program, "POST", "/reset")["status"], 204, "reset")
    expect(stage.control(stage.simulator, "GET", CALLS)["body"], {"calls": []}, "calls")
    expect(stage.control(stage.sink, "GET", DELIVERIES)["body"], {"deliveries": []}, "deliveries")
    expect(stage.call("/charge-service/charges/stop", {})["status"], 204, "rules forgotten")
    stage.system.deliver(stage.sink, {"eventId": "e-6", "tenant": "tenant-a", "entity": "drone", "entityId": "d"})
    delivery = stage.control(stage.sink, "GET", DELIVERIES)["body"]["deliveries"][0]
    expect((delivery["duplicate"], delivery["read"].get("skipped")),
           (False, "no token for the event's tenant"), "sink forgot")


def both_programs_name_their_version(stage):
    versions = [stage.control(p, "GET", "/version")["body"] for p in (stage.simulator, stage.sink)]
    expect([v["component"] for v in versions], ["simulator", "event-sink"], "components")
    expect({(v["version"], v["sourceSha256"]) for v in versions},
           {(common.VERSION, common.source_hash())}, "identity")


SCENARIOS = (calls_are_recorded_in_order, answers_follow_the_rules, sends_arrive_as_scripted,
             the_sink_reads_before_it_answers, a_state_not_yet_readable_is_recorded,
             duplicates_and_unreadable_events_are_recorded,
             what_is_no_event_is_recorded_all_the_same, reset_forgets_everything,
             both_programs_name_their_version)


def run():
    """Every scenario on a stage of its own: {name: "pass" or what failed}."""
    results = {}
    for scenario in SCENARIOS:
        stage = Stage()
        try:
            scenario(stage)
            results[scenario.__name__] = "pass"
        except AssertionError as failure:
            results[scenario.__name__] = f"fail: {failure}"
        finally:
            stage.stop()
    return results


if __name__ == "__main__":
    outcome = run()
    print(json.dumps(outcome, indent=2))
    sys.exit(0 if set(outcome.values()) == {"pass"} else 1)
