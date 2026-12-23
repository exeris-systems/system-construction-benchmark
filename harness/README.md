# Harness

The target run flow is: `prepare → launch → execute → test → collect → DOD → archive`.

The run artifact layout is defined in §11 of the [program plan](../docs/program-plan.md). Integration with `exeris-agent-harness` will be designed after the contract and oracle formats are confirmed.

## Agent brief

[`render_agent_brief.py`](render_agent_brief.py) renders `contract/agent-brief/`, the projection of the contract that a construction agent is shown (§3.11 of the program plan, D-09, D-99, D-100). The directory is never edited by hand: after any change under `contract/`, run the render and commit its result. `--check` fails when the directory is not the render. The render refuses a brief that names the instrument and lists every mention, and it leaves out the frontmatter of a page (D-100). `manifest.json` gives the SHA-256 of every file and `briefHash`, the SHA-256 of the lines `<digest>  <file name>` in order of file name.

## Simulator and event sink

[`actors/simulator.py`](actors/simulator.py) plays the drone command service and the charging service of `contract/external-api.yaml` and sends the telemetry frames and external events of `contract/expected-api.yaml`; [`actors/event_sink.py`](actors/event_sink.py) receives the events of `contract/expected-events.yaml` (D-17, D-18, D-101). Both are passive: the oracle scripts them through a control port and reads there what they recorded. The head of each file lists its two ports and its control operations.

| Program | Service port | Control port | The system is given |
| --- | --- | --- | --- |
| simulator | 9000 | 9001 | `FLEET_DRONE_COMMAND_URL`, `FLEET_CHARGE_SERVICE_URL` |
| event sink | 9100 | 9101 | `FLEET_EVENT_SINK_URL` |

[`actors/control_scenarios.py`](actors/control_scenarios.py) runs both against a stand-in for the system and exits non-zero when a scenario fails; a failure is a defect of the instrument. `GET /version` on a control port gives the version and the SHA-256 of the sources, which a run records in `env.lock`.
