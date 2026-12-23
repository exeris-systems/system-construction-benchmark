"""The core of the oracle: verdicts, evidence, tokens, and the world a check works in.

A check is a function that takes a World, acts on the system through its HTTP API and through the
simulator and the event sink, and states expectations. It observes nothing else of the system
(program plan §4.1). Its verdict is one of four:

    PASS      every expectation held
    FAIL      an expectation did not hold, or a state the check needs was never reached
    UNKNOWN   the instrument could not judge: no answer, a defect of the check, or a check that
              stated no expectation at all, which would pass on a system that does nothing
    UNREACHABLE_IN_PARADIGM   set by the run for a gate outside the arm's declared scope

UNKNOWN is not passing. Every exchange a check makes is kept as evidence beside its verdict.
"""
import base64
import json
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

PASS, FAIL, UNKNOWN, UNREACHABLE = "PASS", "FAIL", "UNKNOWN", "UNREACHABLE_IN_PARADIGM"
ROLES = ("operator", "dispatcher", "platform_administrator", "external_actor")
CHECKS = {}


def check(function):
    """Registers a check under its own name, the one dod.yaml gives as `oracle_check`."""
    CHECKS[function.__name__] = function
    return function


class Failed(Exception):
    """The system does not meet the gate."""


class Unjudged(Exception):
    """The instrument cannot tell whether the system meets the gate."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Signer:
    """Holds the key pair of one run; the system is given the public half only."""

    def __init__(self):
        self._key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def public_pem(self):
        return self._key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()

    def token(self, role, tenant=None, subject=None, expires_in_s=3600, **claims):
        """A token of expected-api.yaml. `claims` overrides or, with None, removes a claim."""
        body = {"sub": subject or f"{role}-of-{tenant or 'platform'}", "role": role,
                "tenant": tenant, "exp": int(time.time()) + expires_in_s, **claims}
        parts = [_b64(json.dumps(part, separators=(",", ":")).encode()) for part in
                 ({"alg": "RS256", "typ": "JWT"}, {k: v for k, v in body.items() if v is not None})]
        signature = self._key.sign(".".join(parts).encode(), padding.PKCS1v15(), hashes.SHA256())
        return ".".join(parts + [_b64(signature)])


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


class Answer:
    """What came back for one request: `status`, and `body` parsed from JSON when it is JSON."""

    def __init__(self, status, body):
        self.status, self.body = status, body

    def get(self, name):
        return self.body.get(name) if isinstance(self.body, dict) else None


def exchange(method, url, body=None, headers=None, timeout=20):
    """One HTTP request. No answer at all is Unjudged: the oracle cannot tell why."""
    data = None if body is None else json.dumps(body).encode()
    headers = {**({"Content-Type": "application/json"} if data else {}), **(headers or {})}
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return Answer(reply.status, _parsed(reply.read()))
    except urllib.error.HTTPError as error:
        with error:
            return Answer(error.code, _parsed(error.read()))
    except OSError as error:
        raise Unjudged(f"no answer to {method} {url}: {getattr(error, 'reason', error)}") from error


def _parsed(raw):
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return {"notJson": raw.decode("utf-8", "replace")}


class Api:
    """The system's API as one caller sees it. Every exchange is added to the world's evidence."""

    def __init__(self, world, role, tenant, token):
        self._world, self.role, self.tenant, self._token = world, role, tenant, token

    def call(self, method, path, body=None, headers=None, **query):
        query = {name: value for name, value in query.items() if value is not None}
        target = path + ("?" + urllib.parse.urlencode(query) if query else "")
        sent = dict(headers or {})
        if self._token is not None:
            sent["Authorization"] = f"Bearer {self._token}"
        if method != "GET" and "Idempotency-Key" not in sent:
            sent["Idempotency-Key"] = self._world.key()
        answer = exchange(method, self._world.system_url + target, body, sent)
        self._world.note("http", role=self.role, tenant=self.tenant, method=method, path=target,
                         request=body, status=answer.status, answer=answer.body)
        return answer

    def get(self, path, **query):
        return self.call("GET", path, **query)

    def post(self, path, body=None, **options):
        return self.call("POST", path, body, **options)

    def put(self, path, body=None, **options):
        return self.call("PUT", path, body, **options)


class World:
    """What one check works in: a tenant of its own, callers, the two actors, and its evidence."""

    def __init__(self, gate, run, window_scale=1.0, poll_s=0.25):
        self.gate, self._run = gate, run
        self.system_url = run.system_url
        self.tenant = self.other_tenant(0)
        self.parameters = run.parameters
        self.evidence, self.expectations, self._keys = [], 0, 0
        self._window_scale, self._poll_s = window_scale, poll_s
        self._sink_from = self._sink_seq()

    # --- identity
    def other_tenant(self, number):
        """A tenant no other check uses. Number 0 is the check's own."""
        return f"{self._run.run_id}-{self.gate.lower()}-{number}"

    def api(self, role, tenant=None, **claims):
        if role not in ROLES:
            raise ValueError(f"no role {role!r}")
        tenant = None if role == "platform_administrator" else tenant or self.tenant
        return Api(self, role, tenant, self._run.signer.token(role, tenant, **claims))

    def key(self):
        self._keys += 1
        return f"{self.tenant}-k{self._keys}"

    def name(self, what):
        """A name for shared data, such as a location, that no other check gives."""
        return f"{self.tenant}-{what}"

    # --- evidence and expectations
    def note(self, kind, **entry):
        self.evidence.append({"at": now(), "kind": kind, **entry})

    def expect(self, holds, what):
        """States one expectation of the gate."""
        self.expectations += 1
        self.note("expectation", what=what, holds=bool(holds))
        if not holds:
            raise Failed(what)

    def equal(self, actual, expected, what):
        self.expect(actual == expected, f"{what}: expected {expected!r}, got {actual!r}")

    def reached(self, holds, what):
        """A state the check needs before it can judge. It is no expectation of the gate."""
        self.note("precondition", what=what, holds=bool(holds))
        if not holds:
            raise Failed(f"precondition not reached: {what}")

    def populated(self, items, what):
        """Guards an expectation over a collection against holding because nothing is there."""
        if not items:
            raise Unjudged(f"nothing to judge: {what} is empty")
        return items

    def window(self, parameter):
        return self.parameters[parameter] * self._window_scale

    def eventually(self, read, holds, within_s):
        """Polls `read` until `holds(value)` or the window has passed; returns the last value."""
        deadline = time.monotonic() + within_s
        while True:
            value = read()
            if holds(value) or time.monotonic() >= deadline:
                return value
            time.sleep(self._poll_s)

    # --- the simulator and the event sink
    def send(self, operation, body, token=None):
        """Has the simulator send one frame or external event; returns the system's answer."""
        token = token or self._run.signer.token("external_actor", self.tenant)
        sends = {"sends": [{"operation": operation, "token": token, "body": body}]}
        sent = self._control(self._run.simulator_control, "POST", "/send", "sent", sends)
        answer = sent[0].get("answer") if sent and isinstance(sent[0], dict) else None
        if not isinstance(answer, dict):
            raise Unjudged(f"the simulator did not report the answer to {operation}")
        self.note("sent", operation=operation, body=body, answer=answer)
        if answer.get("status") is None:
            raise Unjudged(f"no answer to {operation}: {answer.get('error')}")
        return Answer(answer["status"], answer.get("body"))

    def events(self, **fields):
        """Deliveries to the sink since the check began, for its tenant, equal on `fields`."""
        path = f"/deliveries?after={self._sink_from}"
        found = [d for d in self._control(self._run.sink_control, "GET", path, "deliveries")
                 if isinstance(d, dict) and d.get("tenant") == self.tenant
                 and all(d.get(k) == v for k, v in fields.items())]
        self.note("events", match=fields, found=[d.get("event") for d in found])
        return found

    def _sink_seq(self):
        self._run.sink_reads(self.tenant)
        deliveries = self._control(self._run.sink_control, "GET", "/deliveries", "deliveries")
        last = deliveries[-1].get("seq") if deliveries and isinstance(deliveries[-1], dict) else 0
        if not isinstance(last, int):
            raise Unjudged("the event sink numbers its deliveries with no sequence")
        return last

    def _control(self, base, method, path, field, body=None):
        """The list `field` of a control port's answer; anything else is the instrument's fault."""
        answer = exchange(method, base + path, body)
        listed = answer.get(field)
        if answer.status != 200 or not isinstance(listed, list):
            raise Unjudged(f"{method} {path} on a control port answered {answer.status} without {field}")
        return listed


def judge(function, world):
    """Runs one check and returns its result: verdict, reason and evidence."""
    started = now()
    try:
        function(world)
        verdict, reason = PASS, None
        if world.expectations == 0:
            verdict, reason = UNKNOWN, "the check stated no expectation"
    except Failed as failure:
        verdict, reason = FAIL, str(failure)
    except Unjudged as unjudged:
        verdict, reason = UNKNOWN, str(unjudged)
    except Exception:  # a defect of the check is the instrument's, never the system's
        verdict, reason = UNKNOWN, "defect of the check:\n" + traceback.format_exc()
    return {"gate": world.gate, "check": function.__name__, "verdict": verdict, "reason": reason,
            "startedAt": started, "endedAt": now(), "expectations": world.expectations,
            "evidence": world.evidence}
