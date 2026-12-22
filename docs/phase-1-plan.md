---
title: "Phase 1 plan — contract, oracle, and calibration"
type: methodology
visibility: public
owning-repo: system-construction-benchmark
status: active
last-verified: 2026-10-22
---

# Phase 1 plan — contract, oracle, and calibration

## Goal

Build the instrument that every later phase measures with: a frozen-ready campaign contract, an
external oracle, the simulator and event sink it observes through, and a mutation suite it catches in
full, calibrated against two independent reference implementations. Phase 1 runs no scored construction
agent and compares no arms (program plan §14).

## Exit criteria

- The contract artifacts of program plan §3.1 exist, with every entity, field, action, endpoint and
  event named (D-14), and every gated requirement carrying `rationale`, `motivating_arm`,
  `reachable_without`, an oracle check and mutation IDs (§3.2, D-46).
- The agent brief is rendered from `contract/`, never written by hand, and hashed (§3.11, D-09).
- The simulator and the event sink are versioned, and their control scenarios give the same result
  on both reference implementations (§13, D-17, D-18).
- The oracle returns `PASS` on every in-scope gate of both reference implementations — Exeris and
  Spring vanilla — and detects 100% of the approved mutants (§4.4, §4.5, D-15).
- Repeated oracle runs against an unchanged reference produce no unexplained change; time-dependent
  gates and UI gates have a measured flakiness, and any above 5% is moved to the descriptive section
  (§3.8, D-05, D-20).
- The coverage declaration and `arms.yaml` are complete, and the neutrality audit has run under its
  published procedure with its comment window closed (§3.4, §3.9, D-03).
- Instrument cost is recorded per category in `harness/instrument-cost.json` (§12.3, D-40).

## Done

| Artefact | State |
| --- | --- |
| `contract/domain-profile.md` | tenancy, autonomy, actors and channels, telemetry order, airspace graph, slots, scale, time, regulatory provenance |
| `contract/system-requirements.yaml` | 49 requirements with parameters, parameter constraints and vocabulary |
| `contract/domain-model.yaml` | entities, fields, states and actions (D-14) |
| `contract/expected-api.yaml` | 51 operations with their roles, requirements, payloads and errors |
| `contract/external-api.yaml` | drone commands, charge-service requests, event delivery, and the process configuration |
| `contract/expected-events.yaml` | 37 events with their entity, their requirements and what each carries |
| `contract/dod.yaml` | 135 gates, 20 of them of the user interface, each with its rationale, its check and its mutants |
| `contract/failure-scenarios.yaml` | 14 scenarios, REC-1 to REC-3 among them |
| `mutants/mutants.yaml` | the 138 defects the oracle must catch, with the gates that must fail on each |
| `contract/anti-requirements.md` | user-visible and technical items, synchronised with brief §8 |
| `contract/agent-brief/` | the projection an agent is shown, rendered by `harness/render_agent_brief.py`, with the hash of each file and of the brief |

Track S — requirements elicitation measured per model — runs in parallel and does not feed the
contract (D-45, D-46). The cost of this order: every gate's rationale is the contract author's own,
not derived from independent user stories, and every report says so (D-46).

## Work, in dependency order

1. **Take the instrument's vocabulary out of what an agent reads.** The files copied into the
   brief name arms, the harness, Track S and decisions; `render_agent_brief.py --vocabulary` lists
   every mention. The sources are reworded, and the listing then fails the check (D-99).
2. **Build the simulator and the event sink.** Drones, charging service, and readiness, waypoint and
   arrival sources as one versioned component, with control scenarios whose result is
   arm-independent by construction (D-17). The sink deduplicates by `eventId` and queries the API on
   receipt, which makes publication before commit observable (D-18).
3. **Build the oracle, gate group by gate group**, each check observing only at the process boundary
   and publishing the distribution behind an aggregate verdict (§4.1): registration, validation and
   query; tenancy and access; telemetry and connectivity; charging; missions, routing and airspace;
   durable execution and recovery; events and idempotency; user interface.
4. **Write the mutation suite**: every mutant of `mutants/mutants.yaml` as a reproducible broken
   build, with the checks that must fail on it (§4.5).
5. **Build the two reference implementations** — Exeris and Spring vanilla — from the contract,
   agent-built if convenient; they are instrument, never shown to a scored run, and implement the
   construction contract only (D-15).
6. **Calibrate.** Both references pass; every mutant is caught for its intended reason; repeated runs
   are stable; the flakiness trials of D-05 and D-20 are recorded.
7. **Declare coverage and arms**, run the neutrality audit under its published procedure, and open
   the comment window (D-03).
8. **Version the contract** (`CONTRACT_VERSION` 1.0.0) and hand over to Phase 2. The contract is
   frozen with the preregistration in Phase 3 (§12.2).

## Out of scope

Agent runs of any kind, arm comparison, Domain B (its contract is frozen in Campaign 1's
preregistration, D-07), and runtime measurement.
