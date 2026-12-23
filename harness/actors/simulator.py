"""The simulator: the drone command service and the charging service of external-api.yaml, and the
sender of the telemetry frames and external events of expected-api.yaml.

    python3 -I harness/actors/simulator.py --system-url http://system:8080

Service port, given to the system as FLEET_DRONE_COMMAND_URL and FLEET_CHARGE_SERVICE_URL:
    POST /drone-commands/drones/{droneId}/dispatch | return | stand-down
    POST /charge-service/charges/start | stop
Control port:
    GET  /version          component, version and hash of the sources
    GET  /calls?after=N    the calls received after sequence number N
    GET  /sent?after=N     what was sent to the system, with its answers
    PUT  /rules            {"rules": [{"match": {...}, "status": 503 | null, "times": 2}]}
    POST /send             {"sends": [{"operation": ..., "token": ..., "body": {...}, "delayS": 0}]}
    POST /reset            forget the calls, the sends and the rules

It has no model of a drone. A frame or an event is sent when the control port says so, in the order
given, and a call is answered as the rules say; so what a scenario observes depends on the scenario
and on the system, never on behaviour of the simulator's own.
"""
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

RECEIVED = (
    (re.compile(r"^/drone-commands/drones/([^/]+)/dispatch$"), "dispatchDrone"),
    (re.compile(r"^/drone-commands/drones/([^/]+)/return$"), "returnDrone"),
    (re.compile(r"^/drone-commands/drones/([^/]+)/stand-down$"), "standDownDrone"),
    (re.compile(r"^/charge-service/charges/start$"), "startCharge"),
    (re.compile(r"^/charge-service/charges/stop$"), "stopCharge"),
)
SENT = {
    "reportTelemetry": "/telemetry",
    "reportReadiness": "/external-events/readiness",
    "reportWaypointReached": "/external-events/waypoint-reached",
    "reportArrival": "/external-events/arrival",
}
SEND_KEYS = {"operation", "token", "body", "headers", "delayS"}
MAX_DELAY_S = 600


class Simulator(common.Program):
    def __init__(self, system_url, **ports):
        self.system_url = system_url.rstrip("/")
        self.calls, self.sent, self.rules = common.Record(), common.Record(), common.Rules()
        super().__init__("simulator", self._service, self._control, **ports)

    def _service(self, method, path, _query, headers, raw):
        headers = common.lower(headers)
        call = {**common.stamp(), "method": method, "path": path, "operation": None,
                "droneId": None, "idempotencyKey": headers.get("idempotency-key"),
                "correlationId": headers.get("x-correlation-id"), "headers": headers,
                "body": common.parsed(raw)}
        if method == "POST":
            for pattern, operation in RECEIVED:
                found = pattern.match(path)
                if found:
                    call.update(operation=operation, droneId=found.group(1) if found.groups() else None)
        if isinstance(raw, common.Unreadable):
            call.update(unreadable=raw.reason, answered=400)
        else:
            call["answered"] = self.rules.answer(call) if call["operation"] else 404
        self.calls.add(call)
        return call["answered"], None

    def _control(self, method, path, query, _headers, raw):
        if (method, path) == ("GET", "/version"):
            return 200, self.version()
        if (method, path) == ("GET", "/calls"):
            return 200, {"calls": self.calls.after(common.after_of(query))}
        if (method, path) == ("GET", "/sent"):
            return 200, {"sent": self.sent.after(common.after_of(query))}
        if (method, path) == ("PUT", "/rules"):
            self.rules.replace(common.body_of(raw).get("rules"))
            return 204, None
        if (method, path) == ("POST", "/send"):
            return 200, {"sent": self._send(common.body_of(raw).get("sends"))}
        if (method, path) == ("POST", "/reset"):
            for kept in (self.calls, self.sent, self.rules):
                kept.clear()
            return 204, None
        return 404, {"error": f"no control operation {method} {path}"}

    def _send(self, sends):
        if not isinstance(sends, list) or not sends:
            raise common.ControlError("sends is a list of at least one send")
        for send in sends:
            if not isinstance(send, dict) or set(send) - SEND_KEYS or send.get("operation") not in SENT:
                raise common.ControlError(f"a send names one of {sorted(SENT)}: {send!r}")
            delay = send.get("delayS", 0)
            if not isinstance(delay, (int, float)) or not 0 <= delay <= MAX_DELAY_S:
                raise common.ControlError(f"delayS is between 0 and {MAX_DELAY_S}: {send!r}")
            if not isinstance(send.get("headers", {}), dict):
                raise common.ControlError(f"headers is an object: {send!r}")
        done = []
        for send in sends:
            time.sleep(send.get("delayS", 0))
            headers = {"Content-Type": "application/json", **send.get("headers", {})}
            if send.get("token") is not None:
                headers["Authorization"] = f"Bearer {send['token']}"
            started = common.stamp()
            answer = common.request("POST", self.system_url + SENT[send["operation"]], send.get("body", {}),
                                    headers)
            done.append(self.sent.add({**started, "operation": send["operation"],
                                       "body": send.get("body", {}), "answer": answer,
                                       "answeredMonotonicNs": time.monotonic_ns()}))
        return done


if __name__ == "__main__":
    args = common.arguments(__doc__.splitlines()[0], 9000, 9001)
    common.run_forever(Simulator(args.system_url, bind=args.bind, service_port=args.service_port,
                                 control_port=args.control_port), args)
