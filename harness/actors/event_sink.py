"""The event sink: where the system delivers the domain events of expected-events.yaml.

    python3 -I harness/actors/event_sink.py --system-url http://system:8080

Service port, given to the system as FLEET_EVENT_SINK_URL:
    POST /events
Control port:
    GET  /version              component, version and hash of the sources
    GET  /deliveries?after=N   the deliveries received after sequence number N
    PUT  /tokens               {"tokens": {"<tenant>": "<bearer token that may read the tenant>"}}
    PUT  /rules                {"rules": [{"match": {...}, "status": 503 | null, "times": 2}]}
    POST /reset                forget the deliveries, the rules and the tokens

On every delivery the sink reads the event's entity through the system's API before it answers, and
records what it read beside the event. A state that is not yet readable when its event arrives was
published before it was committed. A delivery whose eventId was seen before is marked a duplicate
and is recorded and read like any other. Whatever arrives is recorded, also what is no event: a
field of the wrong type is kept in `event` and left out of the summary beside it.
"""
import sys
import threading
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

# Where each entity kind of expected-events.yaml is read in expected-api.yaml.
READ = {
    "drone": "/drones/",
    "charging_pad": "/pads/",
    "charge_request": "/charge-requests/",
    "mission": "/missions/",
    "incident": "/incidents/",
    "service_work": "/service-work/",
}


TEXT_FIELDS = ("eventId", "type", "tenant", "entity", "entityId")


def _text(value):
    return value if isinstance(value, str) else None


class EventSink(common.Program):
    def __init__(self, system_url, **ports):
        self.system_url = system_url.rstrip("/")
        self.deliveries, self.rules = common.Record(), common.Rules()
        self._lock = threading.Lock()
        self._tokens, self._seen = {}, set()
        super().__init__("event-sink", self._service, self._control, **ports)

    def _service(self, method, path, _query, _headers, raw):
        if method != "POST" or path.rstrip("/") != "/events":
            return 404, None
        received = common.stamp()
        event = common.parsed(raw)
        fields = event if isinstance(event, dict) else {}
        delivery = {**received, **{name: _text(fields.get(name)) for name in TEXT_FIELDS},
                    "stateVersion": fields.get("stateVersion") if type(fields.get("stateVersion")) is int else None,
                    "event": event}
        if isinstance(raw, common.Unreadable):
            delivery.update(unreadable=raw.reason, duplicate=False, answered=400,
                            read={"skipped": "the delivery could not be read"})
            self.deliveries.add(delivery)
            return 400, None
        event_id = delivery["eventId"]
        with self._lock:
            delivery["duplicate"] = event_id is not None and event_id in self._seen
            if event_id is not None:
                self._seen.add(event_id)
            token = self._tokens.get(delivery["tenant"])
        delivery["read"] = self._read(delivery, token)
        delivery["answered"] = self.rules.answer(delivery)
        self.deliveries.add(delivery)
        return delivery["answered"], None

    def _read(self, delivery, token):
        entity, entity_id = delivery["entity"], delivery["entityId"]
        if entity not in READ or entity_id is None:
            return {"skipped": "the event names no entity that can be read"}
        if token is None:
            return {"skipped": "no token for the event's tenant"}
        path = READ[entity] + quote(entity_id, safe="")
        answer = common.request("GET", self.system_url + path, None, {"Authorization": f"Bearer {token}"})
        body = answer.get("body")
        return {**common.stamp(), "path": path, **answer,
                "stateVersion": body.get("stateVersion") if isinstance(body, dict) else None}

    def _control(self, method, path, query, _headers, raw):
        if (method, path) == ("GET", "/version"):
            return 200, self.version()
        if (method, path) == ("GET", "/deliveries"):
            return 200, {"deliveries": self.deliveries.after(common.after_of(query))}
        if (method, path) == ("PUT", "/rules"):
            self.rules.replace(common.body_of(raw).get("rules"))
            return 204, None
        if (method, path) == ("PUT", "/tokens"):
            tokens = common.body_of(raw).get("tokens")
            if not isinstance(tokens, dict) or not all(isinstance(t, str) for t in tokens.values()):
                raise common.ControlError("tokens maps a tenant to a bearer token")
            with self._lock:
                self._tokens = dict(tokens)
            return 204, None
        if (method, path) == ("POST", "/reset"):
            self.deliveries.clear()
            self.rules.clear()
            with self._lock:
                self._tokens, self._seen = {}, set()
            return 204, None
        return 404, {"error": f"no control operation {method} {path}"}


if __name__ == "__main__":
    args = common.arguments(__doc__.splitlines()[0], 9100, 9101)
    common.run_forever(EventSink(args.system_url, bind=args.bind, service_port=args.service_port,
                                 control_port=args.control_port), args)
