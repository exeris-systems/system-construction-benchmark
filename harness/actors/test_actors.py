"""Tests of the simulator, the event sink and their control scenarios."""
import socket
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402
import control_scenarios  # noqa: E402
import event_sink  # noqa: E402
import simulator  # noqa: E402

import yaml  # noqa: E402

CONTRACT = HERE.parent.parent / "contract"


def operations(name):
    """{operationId: (method, path)} of one OpenAPI file of the contract."""
    document = yaml.safe_load((CONTRACT / name).read_text(encoding="utf-8"))
    return {operation["operationId"]: (method, path)
            for path, item in document["paths"].items()
            for method, operation in item.items() if isinstance(operation, dict)}, document


class Contract(unittest.TestCase):
    def test_the_simulator_serves_the_calls_of_external_api(self):
        found, document = operations("external-api.yaml")
        prefix = {"FLEET_DRONE_COMMAND_URL": "/drone-commands", "FLEET_CHARGE_SERVICE_URL": "/charge-service"}
        served = dict((operation, pattern) for pattern, operation in simulator.RECEIVED)
        expected = set(found) - {"deliverEvent"}
        self.assertEqual(set(served), expected)
        for operation in expected:
            method, path = found[operation]
            variable = next(iter(document["paths"][path]["servers"][0]["variables"]))
            self.assertEqual(method, "post")
            self.assertTrue(served[operation].match(prefix[variable] + path.replace("{droneId}", "d-1")),
                            operation)

    def test_the_default_addresses_of_external_api_reach_the_two_programs(self):
        _, document = operations("external-api.yaml")
        configuration = document["x-process-configuration"]
        self.assertEqual(configuration["FLEET_DRONE_COMMAND_URL"]["example"], "http://simulator:9000/drone-commands")
        self.assertEqual(configuration["FLEET_CHARGE_SERVICE_URL"]["example"], "http://simulator:9000/charge-service")
        self.assertEqual(configuration["FLEET_EVENT_SINK_URL"]["example"], "http://sink:9100/events")

    def test_the_simulator_sends_what_an_external_actor_may_send(self):
        found, document = operations("expected-api.yaml")
        actor = {operation["operationId"] for item in document["paths"].values()
                 for method, operation in item.items()
                 if method == "post" and "external_actor" in operation.get("x-roles", [])}
        self.assertEqual(set(simulator.SENT), actor)
        for operation, path in simulator.SENT.items():
            self.assertEqual(found[operation], ("post", path))

    def test_the_sink_reads_every_entity_kind_where_the_api_serves_it(self):
        found, _ = operations("expected-api.yaml")
        events = yaml.safe_load((CONTRACT / "expected-events.yaml").read_text(encoding="utf-8"))
        self.assertEqual(set(event_sink.READ), set(events["values"]["EntityKind"]))
        served = {path for method, path in found.values() if method == "get"}
        for kind, prefix in event_sink.READ.items():
            self.assertTrue(any(p.startswith(prefix + "{") and p.endswith("}") and p.count("{") == 1
                                for p in served), kind)


class Control(unittest.TestCase):
    def test_every_control_scenario_passes(self):
        results = control_scenarios.run()
        self.assertEqual(set(results), {s.__name__ for s in control_scenarios.SCENARIOS})
        self.assertEqual(set(results.values()), {"pass"}, results)

    def test_a_scenario_that_does_not_hold_is_reported(self):
        def the_sink_answers_everything_with_500(stage):
            answer = stage.system.deliver(stage.sink, {"eventId": "e-1"})
            control_scenarios.expect(answer["status"], 500, "delivery")
        kept, control_scenarios.SCENARIOS = control_scenarios.SCENARIOS, (the_sink_answers_everything_with_500,)
        self.addCleanup(setattr, control_scenarios, "SCENARIOS", kept)
        self.assertEqual(control_scenarios.run(),
                         {"the_sink_answers_everything_with_500": "fail: delivery: expected 500, got 204"})


class Parts(unittest.TestCase):
    def test_a_rule_is_refused_when_it_is_not_one(self):
        rules = common.Rules()
        for bad in ("x", [{"times": 1}], [{"status": 99}], [{"status": 200, "times": 0}],
                    [{"status": 200, "match": []}], [{"status": 200, "extra": 1}]):
            with self.assertRaises(common.ControlError, msg=bad):
                rules.replace(bad)

    def test_rules_are_tried_in_order_and_each_is_used_up(self):
        rules = common.Rules()
        rules.replace([{"match": {"operation": "a"}, "status": 500}, {"status": None, "times": 2}])
        self.assertEqual([rules.answer({"operation": o}) for o in "baab"], [None, 500, None, 204])

    def test_the_record_numbers_entries_from_one(self):
        record = common.Record()
        self.assertEqual([record.add({"x": i})["seq"] for i in range(3)], [1, 2, 3])
        self.assertEqual([e["x"] for e in record.after(1)], [1, 2])

    def test_a_request_to_nothing_reports_no_status(self):
        answer = common.request("GET", "http://127.0.0.1:1/")
        self.assertIsNone(answer["status"])
        self.assertIn("error", answer)

    def test_a_body_that_cannot_be_read_is_recorded_and_refused(self):
        stage = control_scenarios.Stage()
        self.addCleanup(stage.stop)
        for program, path in ((stage.simulator, "/charge-service/charges/start"), (stage.sink, "/events")):
            for length in ("many", str(common.MAX_BODY + 1)):
                with socket.create_connection(("127.0.0.1", program.service_port), timeout=5) as wire:
                    wire.sendall(f"POST {path} HTTP/1.1\r\nHost: x\r\nContent-Length: {length}\r\n\r\n{{}}".encode())
                    self.assertTrue(wire.recv(64).startswith(b"HTTP/1.1 400"), (path, length))
        calls = stage.control(stage.simulator, "GET", "/calls")["body"]["calls"]
        deliveries = stage.control(stage.sink, "GET", "/deliveries")["body"]["deliveries"]
        for recorded in (calls, deliveries):
            self.assertEqual([(r["answered"], r["unreadable"]) for r in recorded],
                             [(400, "Content-Length is not a number"),
                              (400, f"the body is longer than {common.MAX_BODY} bytes")])
        self.assertEqual(stage.control(stage.sink, "PUT", "/tokens", {"tokens": {"a": 1}})["status"], 400)

    def test_a_control_request_that_is_not_json_is_refused(self):
        with self.assertRaises(common.ControlError):
            common.body_of(b"[1]")
        with self.assertRaises(common.ControlError):
            common.body_of(b"{")
        with self.assertRaises(common.ControlError):
            common.after_of({"after": "x"})


if __name__ == "__main__":
    unittest.main()
