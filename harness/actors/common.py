"""What the simulator and the event sink share: the record, the scripted answers, the two servers.

Each program serves two ports. The service port is the one the system under test is given; the
control port is the oracle's, and the system is never told of it. Both programs are passive: they
answer as scripted, send what they are told to send, and record everything they receive.
"""
import argparse
import hashlib
import json
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

VERSION = "0.1.0"
ACKNOWLEDGED = 204
RULE_KEYS = {"match", "status", "times"}
MAX_BODY = 1 << 20


class Unreadable(bytes):
    """Stands for a request body that could not be read; `reason` says why."""

    reason = ""

    @classmethod
    def because(cls, reason):
        unreadable = cls()
        unreadable.reason = reason
        return unreadable


class ControlError(Exception):
    """A control request the program cannot carry out as written."""


def stamp():
    """When something was seen: wall time for the record, a monotonic count for ordering."""
    return {"at": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
            "monotonicNs": time.monotonic_ns()}


def source_hash():
    """SHA-256 over the programs of this directory, the identity a run records for them."""
    digest = hashlib.sha256()
    for path in sorted(Path(__file__).resolve().parent.glob("*.py")):
        if not path.name.startswith("test_"):
            digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


class Record:
    """An append-only list; every entry gets the next sequence number, from 1."""

    def __init__(self):
        self._lock = threading.Lock()
        self._entries = []

    def add(self, entry):
        with self._lock:
            entry = {"seq": len(self._entries) + 1, **entry}
            self._entries.append(entry)
            return entry

    def after(self, seq=0):
        with self._lock:
            return [dict(e) for e in self._entries[seq:]]

    def clear(self):
        with self._lock:
            self._entries.clear()


class Rules:
    """Scripted answers. A rule answers the next `times` calls it matches; rules are tried in order.

    `match` gives fields of the recorded call that must be equal; an empty match takes every call.
    `status` is the answer, or null for no answer at all: the connection is closed. A call that no
    rule takes is acknowledged.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._rules = []

    def replace(self, rules):
        if not isinstance(rules, list):
            raise ControlError("rules must be a list")
        parsed = []
        for rule in rules:
            if not isinstance(rule, dict) or set(rule) - RULE_KEYS or "status" not in rule:
                raise ControlError(f"a rule has status and may have match and times: {rule!r}")
            status, times, match = rule["status"], rule.get("times", 1), rule.get("match", {})
            if status is not None and not (isinstance(status, int) and 100 <= status <= 599):
                raise ControlError(f"status is an HTTP status or null: {status!r}")
            if not isinstance(times, int) or times < 1 or not isinstance(match, dict):
                raise ControlError(f"times is a positive integer and match an object: {rule!r}")
            parsed.append({"match": match, "status": status, "left": times})
        with self._lock:
            self._rules = parsed

    def answer(self, call):
        with self._lock:
            for rule in self._rules:
                if rule["left"] and all(call.get(k) == v for k, v in rule["match"].items()):
                    rule["left"] -= 1
                    return rule["status"]
        return ACKNOWLEDGED

    def clear(self):
        self.replace([])


def request(method, url, body=None, headers=None, timeout=10):
    """One HTTP request; never raises for an answer or for the lack of one."""
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as answer:
            return {"status": answer.status, "body": parsed(answer.read())}
    except urllib.error.HTTPError as error:
        with error:
            return {"status": error.code, "body": parsed(error.read())}
    except OSError as error:  # no answer: refused, reset, timed out
        return {"status": None, "error": str(getattr(error, "reason", error))}


def parsed(raw):
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return {"notJson": raw.decode("utf-8", "replace")}


class Handler(BaseHTTPRequestHandler):
    """Reads and writes JSON; `route` is given by the server that owns the handler."""

    protocol_version = "HTTP/1.1"
    route = None

    def log_message(self, format, *args):  # the record is the log
        pass

    def _body(self):
        """The request body. One that cannot be read leaves bytes on the connection, so it closes."""
        declared = self.headers.get("Content-Length") or "0"
        if not declared.isdecimal():
            reason = "Content-Length is not a number"
        elif int(declared) > MAX_BODY:
            reason = f"the body is longer than {MAX_BODY} bytes"
        else:
            return self.rfile.read(int(declared))
        self.close_connection = True
        return Unreadable.because(reason)

    def _handle(self):
        raw = self._body()
        url = urlsplit(self.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        try:
            status, body = self.route(self.command, url.path, query, dict(self.headers.items()), raw)
        except ControlError as error:
            status, body = 400, {"error": str(error)}
        if status is None:
            self.close_connection = True
            return
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        if data:
            self.send_header("Content-Type", "application/json")
        try:
            self.end_headers()
            self.wfile.write(data)
        except OSError:  # the caller went away; what it sent is already recorded
            self.close_connection = True

    do_GET = do_POST = do_PUT = do_DELETE = _handle


class Program:
    """Two servers, service and control, each answering through one routing function."""

    def __init__(self, name, service, control, bind="127.0.0.1", service_port=0, control_port=0):
        self.name = name
        self._servers = [self._server(bind, service_port, service),
                         self._server(bind, control_port, control)]
        self.service_port, self.control_port = (s.server_address[1] for s in self._servers)

    @staticmethod
    def _server(bind, port, route):
        handler = type("Routed", (Handler,), {"route": staticmethod(route)})
        server = ThreadingHTTPServer((bind, port), handler)
        server.daemon_threads = True
        return server

    def start(self):
        for server in self._servers:
            threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
        return self

    def stop(self):
        for server in self._servers:
            server.shutdown()
            server.server_close()

    def version(self):
        return {"component": self.name, "version": VERSION, "sourceSha256": source_hash()}


def body_of(raw):
    """The JSON object of a control request."""
    if isinstance(raw, Unreadable):
        raise ControlError(raw.reason)
    try:
        body = json.loads(raw or b"{}")
    except ValueError as error:
        raise ControlError(f"the body is not JSON: {error}") from error
    if not isinstance(body, dict):
        raise ControlError("the body must be a JSON object")
    return body


def after_of(query):
    try:
        return max(int(query.get("after", 0)), 0)
    except ValueError as error:
        raise ControlError("after is a sequence number") from error


def lower(headers):
    return {name.lower(): value for name, value in headers.items()}


def run_forever(program, arguments):
    program.start()
    print(json.dumps({**program.version(), "servicePort": program.service_port,
                      "controlPort": program.control_port, "systemUrl": arguments.system_url}),
          flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        program.stop()


def arguments(description, service_port, control_port):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--system-url", required=True, help="base address of the system's API")
    parser.add_argument("--bind", default="0.0.0.0")
    parser.add_argument("--service-port", type=int, default=service_port)
    parser.add_argument("--control-port", type=int, default=control_port)
    return parser.parse_args()
