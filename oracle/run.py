"""Runs the oracle against one system and prints the result as JSON.

    python3 -I oracle/run.py < run.yaml > dod-result.json

The run description is read from standard input:

    run_id: r-014                       # names the tenants of the run; letters, digits and dashes
    system:
      url: http://127.0.0.1:8080        # where the oracle reaches the system's API
      port: 8080                        # given to the system as FLEET_HTTP_PORT
      ready_within_s: 120
      commands:                         # each an argument list, run to completion, exit 0
        reset: [./arm, reset]           # empty the store
        start: [./arm, start]           # launch the system and return
        stop:  [./arm, stop]            # SIGTERM
        kill:  [./arm, kill]            # SIGKILL
    simulator:
      control: http://127.0.0.1:9001
      drone_command_url: http://simulator:9000/drone-commands     # as the system reaches it
      charge_service_url: http://simulator:9000/charge-service
    sink:
      control: http://127.0.0.1:9101
      url: http://sink:9100/events
    gates: [DOD-REG-01]                 # optional; every gate of dod.yaml when absent
    unreachable: {DOD-SAGA-01: reason}  # optional; gates outside the arm's declared scope

The system is started once, on an empty store, and every check works in a tenant of its own. The
commands receive the process configuration of external-api.yaml in their environment. A gate whose
check is not written yet is UNKNOWN. The exit status is 0 only when every gate is PASS or
UNREACHABLE_IN_PARADIGM.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import yaml  # noqa: E402

import checks_query  # noqa: E402,F401
import checks_registration  # noqa: E402,F401
import checks_validation  # noqa: E402,F401
import core  # noqa: E402

CONTRACT = HERE.parent / "contract"
VERSION = "0.1.0"
COMMANDS = ("reset", "start", "stop", "kill")
RUN_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")


class RunError(Exception):
    """The run cannot start or go on; nothing is judged."""


def source_hash():
    digest = hashlib.sha256()
    for path in sorted(HERE.glob("*.py")):
        if not path.name.startswith("test_"):
            digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def load(name):
    return yaml.safe_load((CONTRACT / name).read_text(encoding="utf-8"))


class System:
    """The system under test, driven by the commands of the run description alone."""

    def __init__(self, description, environment):
        self.url = description["url"].rstrip("/")
        self._ready_within_s = description.get("ready_within_s", 120)
        self._commands = description["commands"]
        self._environment = {**os.environ, **environment}
        for name in COMMANDS:
            command = self._commands.get(name)
            if not isinstance(command, list) or not command or not all(isinstance(a, str) for a in command):
                raise RunError(f"system.commands.{name} must be a list of arguments")

    def command(self, name):
        try:
            done = subprocess.run(self._commands[name], env=self._environment, capture_output=True,
                                  text=True, timeout=600, check=False)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise RunError(f"command {name} did not run: {error}") from error
        if done.returncode != 0:
            raise RunError(f"command {name} exited {done.returncode}: {done.stderr.strip()[-500:]}")

    def start(self):
        self.command("start")
        deadline = time.monotonic() + self._ready_within_s
        while True:
            try:
                if core.exchange("GET", self.url + "/openapi.json", timeout=5).status == 200:
                    return
            except core.Unjudged:
                pass
            if time.monotonic() >= deadline:
                raise RunError(f"the system did not serve /openapi.json within {self._ready_within_s} s")
            time.sleep(0.5)


class Run:
    """What the checks of one run share."""

    def __init__(self, description, signer):
        self.run_id = description.get("run_id", "")
        if not isinstance(self.run_id, str) or not RUN_ID.match(self.run_id):
            raise RunError("run_id must be 1 to 32 lower-case letters, digits or dashes")
        self.signer = signer
        self.system_url = description["system"]["url"].rstrip("/")
        self.simulator_control = description["simulator"]["control"].rstrip("/")
        self.sink_control = description["sink"]["control"].rstrip("/")
        self.parameters = load("system-requirements.yaml")["parameters"]
        self._reads = {}

    def sink_reads(self, tenant):
        """Gives the sink a token to read `tenant` with; it keeps those of earlier checks."""
        self._reads[tenant] = self.signer.token("operator", tenant, subject="event-sink", expires_in_s=86400)
        answer = core.exchange("PUT", self.sink_control + "/tokens", {"tokens": self._reads})
        if answer.status != 204:
            raise core.Unjudged(f"the event sink answered {answer.status} to its tokens")

    def actors(self):
        versions = {}
        for name, control in (("simulator", self.simulator_control), ("eventSink", self.sink_control)):
            if core.exchange("POST", control + "/reset", {}).status != 204:
                raise RunError(f"{name} did not reset")
            versions[name] = core.exchange("GET", control + "/version").body
        return versions


def results(description, run, gates):
    selected = description.get("gates") or [gate["id"] for gate in gates]
    unreachable = description.get("unreachable") or {}
    by_id = {gate["id"]: gate for gate in gates}
    unknown = [gate for gate in list(selected) + list(unreachable) if gate not in by_id]
    if unknown:
        raise RunError(f"not gates of dod.yaml: {unknown}")
    for gate_id in selected:
        name = by_id[gate_id]["oracle_check"]
        if gate_id in unreachable:
            yield {"gate": gate_id, "check": name, "verdict": core.UNREACHABLE, "reason": unreachable[gate_id]}
        elif name not in core.CHECKS:
            yield {"gate": gate_id, "check": name, "verdict": core.UNKNOWN,
                   "reason": "the oracle has no check for this gate yet"}
        else:
            try:
                yield core.judge(core.CHECKS[name], core.World(gate_id, run))
            except core.Unjudged as unjudged:  # the check's world could not be set up
                yield {"gate": gate_id, "check": name, "verdict": core.UNKNOWN, "reason": str(unjudged)}


def execute(description):
    """The whole run: returns the result document."""
    try:
        signer = core.Signer()
        run = Run(description, signer)
        system = System(description["system"], {
            "FLEET_HTTP_PORT": str(description["system"]["port"]),
            "FLEET_TOKEN_PUBLIC_KEY": signer.public_pem(),
            "FLEET_DRONE_COMMAND_URL": description["simulator"]["drone_command_url"],
            "FLEET_CHARGE_SERVICE_URL": description["simulator"]["charge_service_url"],
            "FLEET_EVENT_SINK_URL": description["sink"]["url"]})
    except (KeyError, TypeError, AttributeError) as error:
        raise RunError(f"the run description is incomplete: {error!r}") from error
    started = core.now()
    try:
        actors = run.actors()
    except core.Unjudged as unjudged:
        raise RunError(str(unjudged)) from unjudged
    system.command("reset")
    try:
        system.start()
        judged = list(results(description, run, [g for g in load("dod.yaml")["gates"] if g.get("gate") is True]))
    except BaseException:
        system.command("stop")
        raise
    # The verdicts stand whatever becomes of the system afterwards; a failed stop is reported.
    try:
        system.command("stop")
        stop_error = None
    except RunError as error:
        stop_error = str(error)
    counts = {verdict: sum(r["verdict"] == verdict for r in judged)
              for verdict in (core.PASS, core.FAIL, core.UNKNOWN, core.UNREACHABLE)}
    return {"runId": run.run_id, "contractVersion": (CONTRACT / "CONTRACT_VERSION").read_text().strip(),
            "oracle": {"version": VERSION, "sourceSha256": source_hash()}, "actors": actors,
            "startedAt": started, "endedAt": core.now(), "stopError": stop_error, "gates": counts,
            "results": judged}


def main():
    try:
        description = yaml.safe_load(sys.stdin.read())
        if not isinstance(description, dict):
            raise RunError("the run description must be a YAML mapping")
        document = execute(description)
    except (RunError, yaml.YAMLError) as error:
        print(f"the run did not take place: {error}", file=sys.stderr)
        return 2
    json.dump(document, sys.stdout, indent=2)
    print()
    passing = document["gates"][core.PASS] + document["gates"][core.UNREACHABLE]
    return 0 if passing == len(document["results"]) else 1


if __name__ == "__main__":
    sys.exit(main())
