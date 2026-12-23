---
title: "Decision register"
type: reference
visibility: public
owning-repo: system-construction-benchmark
status: active
last-verified: 2026-10-22
---

# Pre-Phase-1 decision register

| ID | Decision | Why it blocks / affects the work | Owner | Status |
| --- | --- | --- | --- | --- |
| D-01 | Which database do arms use? | Determines whether H5b compares footprints with a shared runtime dependency. | arkstack-dev | closed 2026-10-22 — see below |
| D-02 | Does Spring + DBOS Transact Java use the same PostgreSQL profile? | Required for a fair H5b and `D-floor` comparison. | arkstack-dev | closed 2026-10-22 — by D-01 |
| D-03 | How is the neutrality audit performed? | Required before freezing the contract. No independent human reviewer is available. | arkstack-dev | closed 2026-10-22 — see below |
| D-04 | Does `DOD-QUERY-09` enter Campaign 1? | Raises the cost for every arm despite satisfying the reachability rule. | arkstack-dev | closed 2026-10-22 — see below |
| D-05 | Does the frontend pass the flakiness trial? | Above 5% result variance, UI gates are descriptive only. | arkstack-dev | deferred — resolved by trial, see below |
| D-06 | How is `D-floor` defined for each arm? | Without it there is no comparable infrastructure vector; the contract author defining competitors' topology is a conflict of interest. | arkstack-dev | closed 2026-10-22 — see below |
| D-07 | Does Domain B belong in Campaign 1 or 2? | Changes preregistration scope and instrument budget. | arkstack-dev | closed 2026-10-22 — see below |
| D-08 | Which model runs Phase 4b? | Determines cost comparability for durable/ops gates. | arkstack-dev | closed 2026-10-22 — see below |
| D-09 | Which contract artifacts does an agent see during a construction run? | Fixes the agent input across arms and knowledge levels; anything visible becomes part of the prompt under the equivalence audit. | arkstack-dev | closed 2026-10-22 — see below |
| D-10 | When does the agent see oracle output? | `false_DONE_rate` is undefined if the agent can run the oracle before declaring done. | arkstack-dev | closed 2026-10-22 — see below |
| D-11 | Is contract derivation measured, and where? | Mixing derivation with construction makes a FAIL ambiguous between a misread requirement and a broken build. | arkstack-dev | superseded by D-45 |
| D-12 | What granularity do trajectories record? | Per-stage routing data cannot be recovered from run-level outcomes after the fact; the harness schema is set in Phase 2. | arkstack-dev | closed 2026-10-22 — see below |
| D-13 | May campaign results feed back into Exeris docs, tooling, or routing? | Tuning the measured inputs on the measurement contaminates later L1–L3 results. | arkstack-dev | closed 2026-10-22 — see below |
| D-14 | Are domain names part of the contract? | Naming entities, fields, and actions is a large share of construction effort and is unrelated to the platform. | arkstack-dev | closed 2026-10-22 — see below |
| D-15 | What implementation is the oracle calibrated against? | Mutants are mutations of a passing implementation; an oracle calibrated on one arm only may encode that arm. | arkstack-dev | closed 2026-10-22 — see below |
| D-16 | What autonomy model and precedence does the domain have? | Without a precedence rule two correct implementations diverge and the oracle has no single answer. | arkstack-dev | closed 2026-10-22 — see below |
| D-17 | Who are the external actors and how does the system reach them? | Determines `external-api.yaml` and makes the simulator part of the instrument. | arkstack-dev | closed 2026-10-22 — see below |
| D-18 | How does the oracle observe domain events? | Without a contract channel, agents reach for a broker and H5 is contaminated. | arkstack-dev | closed 2026-10-22 — see below |
| D-19 | How is telemetry ordered across drone restarts? | A sequence number alone rejects fresh frames after a reboot. | arkstack-dev | closed 2026-10-22 — see below |
| D-20 | How are time-dependent behaviours judged? | Silence detection depends on the server clock; it is the largest source of flakiness. | arkstack-dev | closed 2026-10-22 — see below |
| D-21 | What do scale, heterogeneity, and concurrency mean for gates? | Declared scale must not become a hidden performance criterion. | arkstack-dev | closed 2026-10-22 — see below |
| D-22 | What role do regulations play? | Regulation is the strongest neutral provenance, but compliance and GDPR erasure would pull in untested surfaces. | arkstack-dev | closed 2026-10-22 — see below |
| D-23 | Single- or multi-tenant, and how does identity cross the boundary? | Decides the security gates, M-12, and whether crypto is an exercised surface. | arkstack-dev | closed 2026-10-22 — see below |
| D-24 | What values do the requirement parameters take? | Without values the oracle has no single correct answer. | arkstack-dev | closed 2026-10-22 — see below |
| D-25 | May a drone charge while it has open service work? | SR-INV-05. | arkstack-dev | closed 2026-10-22 — see below |
| D-26 | What happens to a mission after `mission_pause_timeout_s`? | SR-TEL-05. | arkstack-dev | closed 2026-10-22 — see below |
| D-27 | What is the source of truth for a full charge? | SR-CHARGE-04. | arkstack-dev | closed 2026-10-22 — see below |
| D-28 | Does expiry of a restriction restore withdrawn approvals? | SR-ROUTE-03b. | arkstack-dev | closed 2026-10-22 — see below |
| D-29 | Does an inspection mission have a landing slot? | SR-SAGA-01/02 reserve take-off and landing slots for every mission. | arkstack-dev | closed 2026-10-22 — by D-34 |
| D-30 | What correlation do tenants' events carry in a cross-tenant fan-out? | SR-X-02. | arkstack-dev | closed 2026-10-22 — see below |
| D-31 | Can a dispatcher take over a drone whose connectivity is `lost`? | SR-INV-01 vs SR-OVR-01. | arkstack-dev | closed 2026-10-22 — see below |
| D-32 | How does telemetry report position? | Matching coordinates would bring geometry back into routing. | arkstack-dev | closed 2026-10-22 — see below |
| D-33 | Who chooses a mission's route and drone? | If the system plans routes or assigns drones, the oracle must judge solution quality. | arkstack-dev | closed 2026-10-22 — see below |
| D-34 | What is a slot? | SR-SAGA-01/02 rest on slots that were not defined. | arkstack-dev | closed 2026-10-22 — see below |
| D-35 | When is an in-flight mission affected by a restriction? | Progress along a route is not observable when position is only a corridor. | arkstack-dev | closed 2026-10-22 — see below |
| D-36 | How are user stories written? | Stories written after the requirements easily paraphrase them, and Track S then measures copying. | arkstack-dev | superseded by D-46 |
| D-37 | What does a Track S run receive? | Without the brief, Track S is penalised for scope it never saw. | arkstack-dev | superseded by D-47 |
| D-38 | What run matrix does Campaign 1 have, and through which channel? | Subscription throughput, not money, limits the program; trimming the matrix during the campaign would look like selecting results. | arkstack-dev | closed 2026-10-22 — see below |
| D-39 | Which models run scored sessions, and on which harness? | The harness dominates token counts; mixing harnesses in one comparison confounds harness with model. | arkstack-dev | closed 2026-10-22 — see below |
| D-40 | How is the instrument's cost measured? | Self-reported active seconds cannot be checked and claim false precision. | arkstack-dev | closed 2026-10-22 — see below |
| D-41 | What happens when a human intervenes in a scored run? | Human guidance is neither identical across arms nor reproducible, and the contract author knows one arm best. | arkstack-dev | closed 2026-10-22 — see below |
| D-42 | How is a frozen set shown to predate its use? | A tag can be moved and a commit date is set by the author; neither proves time. | arkstack-dev | closed 2026-10-22 — see below |
| D-43 | How are interviews produced? | A self-played interview has no information asymmetry; relaying four chat sessions by hand puts a human in the loop. | arkstack-dev | superseded by D-45 |
| D-44 | Do UI gates enter Campaign 1? | Generated UI on some arms and hand-written UI on others can make H1 a statement about frontend generation alone. | arkstack-dev | closed 2026-10-22 — see below |
| D-45 | What does Track S measure? | User stories cannot both ground the reference contract and be the output a model is scored on. | arkstack-dev | closed 2026-10-22 — see below |
| D-46 | What justifies a DOD gate, and what are the story runs so far? | Without stories as provenance, a gate needs another justification. | arkstack-dev | closed 2026-10-22 — see below |
| D-47 | What do Track S roles receive? | The brief is split between instruments and subject. | arkstack-dev | closed 2026-10-22 — see below |
| D-48 | Which instruments and subjects does Track S use? | An instrument must be fixed, calibrated and reproducible; a subject must not be judged by its own family. | arkstack-dev | closed 2026-10-22 — see below |
| D-49 | How does a Track S draft change after a failed calibration? | The persona failed its first calibration, and the procedure is versioned but not yet tagged. | arkstack-dev | closed 2026-10-22 — see below |

Closed decisions must state their evidence, date, author, and impact on the contract or preregistration. Rejected decisions are retained.

## Closed decisions

### D-01 — One database profile for every arm

Every arm needs a database to persist state; the database engine is a deployment choice, not a contract item. All arms run against the same PostgreSQL version and profile, recorded in `env.lock`. The store is a shared dependency: it is counted in each arm's `D-floor` vector identically and is not a point of comparison. H5b therefore compares the footprint of the application unit only. This also settles D-02.

Impact: `contract/arms.yaml`; program plan §12.1 (H5b); `D-floor` definitions.

### D-03 — Reproducible, not independent, audits

No independent human reviewer is available, and a model configured by the contract author is not outside the project. The neutrality audit (and the prompt equivalence audit, program plan §10) is therefore reproducible instead of independent: the procedure — prompt, models, exact input — is published in the preregistration before the result is seen; several auditor models, preferably from different vendors, run it, and their raw answers are published in full; a public comment window with a fixed deadline opens before the contract freezes. Every report states that the audit was run by models configured by the contract author according to a published procedure and is not independent.

Impact: program plan §3.4, §10; preregistration.

### D-04 — `DOD-QUERY-09` enters Campaign 1

After D-33, SR-ROUTE-02 is the dispatcher's tool for choosing a mission's drone, not an optional extra. It is also the only gate behind the coverage entry "graph: not exercised; transitive query exercised". Its cost is the same for every arm.

Impact: Campaign 1 DOD; coverage declaration.

### D-05 — Frontend flakiness is decided by a trial

Not a decision but a Phase 1 procedure: N runs of the UI gates on both reference implementations (D-15), against the 5% variance threshold. The result decides. The frontend scope is decided by D-44.

Impact: Phase 1 plan.

### D-06 — `D-floor` by rule, resolved against Exeris

`D-floor` for each arm is the minimal single-node topology given in the vendor's official documentation, with a citation. Every ambiguity is resolved in the competitor's favour — the smaller process count is taken. A rule that is asymmetric against the contract author is the only defence that works without an independent reviewer.

Impact: program plan §7.8; `contract/arms.yaml`.

### D-07 — Domain B runs in Campaign 2, frozen in Campaign 1

Domain B runs in Campaign 2, but its contract is frozen and hashed in the Campaign 1 preregistration, before any Domain A result exists, so it cannot be chosen after seeing the first numbers. The Campaign 1 report is labelled "Domain A only; Domain B frozen on YYYY-MM-DD, runs in Campaign 2". Domain B remains held out (D-13).

Impact: preregistration; program plan §5, §14.

### D-08 — Phase 4b uses the Phase 4 model

The durable/ops subset runs on the same pinned model as Phase 4. Otherwise its costs are not comparable with the full arms and the §15 table loses its meaning.

Impact: program plan §14.

### D-09 — Agent-facing contract in the construction track

Knowledge levels L0–L3 vary knowledge of the **platform**; knowledge of the **domain** is held constant. Every construction run, at every level, receives the same agent-facing projection of the contract:

| Artifact | Visible to the agent |
| --- | --- |
| `domain-profile.md`, `system-requirements.yaml`, `domain-model.yaml` | yes |
| `expected-api.yaml`, `external-api.yaml`, `expected-events.yaml` | yes — the oracle observes at the process boundary, so the boundary shape is part of the task |
| `anti-requirements.md` | yes — without it arms diverge on unrequested scope and cost stops being comparable |
| `dod.yaml` — `id`, `requirement` | yes |
| `dod.yaml` — `oracle_check`, `mutation_tests`, `motivating_arm`, `reachable_without` | no — instrument metadata |
| `failure-scenarios.yaml` | behaviour only (e.g. "survives SIGKILL"); harness timing and REC-1/2/3 parameters are not |
| `oracle/`, `mutants/` | no |
| `arms.yaml`, `coverage-declaration.md`, `neutrality-audit.md`, `preregistration/` | no — they disclose the hypotheses |
| `change-scenarios.yaml.age` | no — sealed until the construction phase ends |

The projection is generated from `contract/` into `contract/agent-brief/`, never maintained by hand. Its hash is part of `promptHash` and `env.lock`, and it is covered by the prompt equivalence audit.

Impact: Phase 2 harness (render step), Phase 3 prompts, `env.lock`.

### D-10 — Oracle visibility

The oracle is hidden until the agent's first "done" declaration. From then on the agent receives the oracle result after each declaration, which is what `self_correction` and `turns_to_true_done` measure.

Impact: Phase 2 harness loop; §7.2 metrics are defined against this protocol.

### D-11 — Specification track (Track S)

**Superseded by D-45.**

Contract derivation is measured as a separate track, not inside construction:

- **Input:** the world brief and the `in_contract` user stories (the `provenance` texts), without the DOD (D-37).
- **Output:** a contract written by the agent.
- **Scoring:** item-level comparison with the reference contract — reference DOD items covered, missed, and items added beyond the anti-requirements.
- The contract contains no technology names, so Track S is platform-independent: it runs per model, without arms.

A chained track (S → construction on the agent's own contract → reference oracle) is permitted as a descriptive, end-to-end result only. It never replaces the construction track and is not used for arm comparisons.

Track S is the specification stage of the Planner/Executor/Verifier split excluded by §16; it is admitted alone because it needs no arm matrix. The other roles remain out of scope.

Impact: §1.2 gains a pointer to Track S; preregistration lists it as a separate, model-only measurement.

### D-12 — Trajectory granularity

Outcomes are recorded per gate, not only per run. Each turn in `trajectory.jsonl` carries a stage label (`spec`, `build`, `verify`, `change`) and the DOD area being worked on. This is the minimum needed to derive per-stage, per-model routing data from campaign runs.

Impact: Phase 2 harness schema; `metrics.json` and `dod-result.json` gain per-gate records.

### D-13 — Feedback into Exeris and held-out data

Campaign data may be used to improve Exeris documentation, tooling, and routing, but a change to any of them is a change to the measured input: it requires a new `campaignId` (the docs and tooling commits are already in `env.lock`). Domain B is held out: no docs, tooling, prompt, or routing change is tuned on Domain B results. It is the only test of whether those changes generalise beyond Domain A. This holds whether Domain B lands in Campaign 1 or 2 (D-07).

Impact: §9.4 invalidation rule; preregistration states the held-out domain.

### D-14 — Domain names are contract content

Names of entities, fields, actions, endpoints, events, and UI accessible names are fixed by the contract in `domain-model.yaml`, `expected-api.yaml`, and `expected-events.yaml`, and an agent receives them (D-09) instead of inventing them. Naming effort is contract design: it is recorded under that category in `harness/instrument-cost.json`, and it never enters a run's construction cost.

Impact: Phase 1 contract artifacts; instrument-cost categories.

### D-15 — Two reference implementations for oracle calibration

The oracle is calibrated against reference implementations of the frozen campaign contract on two arms: Exeris and Spring vanilla. Phase 1 exits only when the oracle gives `PASS` on every in-scope gate of both and detects 100% of the mutants derived from them. A gate that passes on one reference and not the other is a defect in the contract or the oracle until shown otherwise.

Reference implementations may be agent-built; they are instrument artifacts, so their construction is never scored. Their cost, human and token, is reported under §12.3. They are never exposed to a scored run (D-09), and they implement the construction contract only — never the sealed change scenarios.

Impact: Phase 1 exit criteria; mutant set provenance; §12.3 instrument cost.

### D-16 — Supervisory autonomy with fixed precedence

The system supervises; flight control is on the drone and outside the system. Missions need dispatcher approval; approval can be invalidated in flight. Precedence: airspace restriction > critical battery > operator/dispatcher decision > mission plan. A dispatcher can take over a drone; taken over is a flag orthogonal to the operational state. While it is set, restriction and critical-battery policies still act, the mission plan does not advance by itself, and warning-level policies emit their events and record requests that take effect after release.

Impact: `contract/domain-profile.md` §2; requirements for approval, takeover, and policy conflicts.

### D-17 — External actors and the simulator

The system is a single-node central backend. Drones, the charging service, and readiness/waypoint sources are external actors played by a simulator. The simulator and the event sink are instrument: one version for every arm, hashed in `env.lock`, calibrated by control scenarios whose result is arm-independent by construction. What the system calls is a contract artifact, `external-api.yaml`, visible to the agent. Outbound commands and charge-service requests are at-least-once and carry an idempotency key (mutant M-17).

Impact: program plan §3.1, §3.11, §9.3, §13; `contract/domain-profile.md` §3.

### D-18 — Events by webhook to a sink

Domain events are delivered by HTTP webhook to an event sink in the harness, at-least-once, each with a unique `eventId`. On receipt the sink queries the API immediately; the state the event represents must already be visible, which makes publication before commit (M-05) observable. Duplicates with the same `eventId` are accepted and deduplicated by the oracle. A polled event feed was rejected because it does not expose publication before commit as directly. No broker is required by the contract.

Impact: `expected-events.yaml`; program plan §7.7.

### D-19 — Telemetry order is (device session, sequence)

Every frame carries a device session number that increases on every drone restart; order is the pair `(session, sequence)`, and a higher session supersedes every lower one. The device timestamp is recorded and never used for ordering. A monotonic session number is required: an opaque session identifier cannot distinguish a new session from a late frame of an old one. A frame older than the last processed frame of the same session is kept in history and does not change current state (mutant M-18).

Impact: SR-TEL-01; `contract/domain-profile.md` §4.

### D-20 — Time by tolerance windows

Time-dependent behaviour is specified as a window `[T, T + Δ]` with a generous `Δ`. The harness does not control the system's clock and the API exposes no time-control hook, which would be implementation leakage. Time-dependent gates have measured flakiness and move to the descriptive section above 5% variance on an unchanged implementation.

Impact: SR-TEL-03 and every timeout requirement; program plan §13.

### D-21 — Scale as data, concurrency as invariants

Declared scale (a few hundred drones, tens of pads per tenant) is data context for pagination and contention, never load: the harness does not drive fleet-scale telemetry during functional gates. Concurrency gates check invariants — no double-booked resource, an explicit reason for every losing mission — never which mission won. Heterogeneity is in data (capabilities, connector type), not in protocols. Two mission types: delivery and inspection.

Impact: `contract/anti-requirements.md`; program plan §4.1; `contract/domain-profile.md` §5, §7.

### D-22 — Regulation as provenance only

EU drone regulation is cited as provenance, never as compliance: 2019/947 Art. 15 (geographical zones) and Annex UAS.SPEC.050 (maintenance records), 2021/664 Art. 9 (geo-awareness: restrictions with validity and version) and Art. 10 (flight authorisation per flight, updated or withdrawn in flight). GDPR is provenance for isolation and access control only; retention and erasure are anti-requirements, because they would pull in scheduling and crypto-shredding and favour event-sourced designs.

Impact: `contract/domain-profile.md` §9; `contract/anti-requirements.md`.

### D-23 — Multi-tenant, token verified by public key

The system is a multi-tenant service for drone-fleet operators. Drones, missions, pads, incidents, and service work are tenant-private; corridors, zones, and restrictions are shared and managed by a platform administrator, who sees tenant data only as the aggregate impact of a restriction. No pads are shared between tenants. Roles: operator, dispatcher, platform administrator.

Identity crosses the boundary as a JWT signed by the harness with a private key; the system holds only the public key and verifies. Boundary standards (HTTP, OpenAPI, JSON, JWT) are not implementation leakage (program plan §3.3). Signature verification makes crypto an exercised surface, declared as such in the coverage declaration. A restriction that aborts missions of several tenants must not leak one tenant's incidents or events to another (mutant M-19).

Impact: program plan §3.3, §3.9, §4.5; `contract/domain-profile.md` §1.

### D-24 — Parameter values and constraints

The proposed values in `system-requirements.yaml` → `parameters` are adopted, with `degraded_recovery_ratio` added as link hysteresis and `parameter_constraints` protecting the relations between values (e.g. a drone eligible for a mission must not immediately cross the warning threshold). Latency is not a degradation criterion: it compares the device clock with the system clock and measures their synchronisation, not the system. Gaps in the sequence suffice and are deterministic.

Impact: `system-requirements.yaml`. A full mission-pause timeout path takes about 165 s per oracle scenario; `mission_pause_timeout_s` is the first candidate to shorten if oracle time matters.

### D-25 — Charging during service work

Allowed. Service work is a fact orthogonal to the operational state, so a drone can have open service work and be charging; a ban has no domain basis.

Impact: SR-INV-05; vocabulary.

### D-26 — Mission after the pause timeout

Aborted; reservations are released with compensation events; the drone stays `lost` with its connectivity incident open.

Impact: SR-TEL-05.

### D-27 — Full charge comes from telemetry

Telemetry is the only source of truth for battery level. A charging-service callback would add a second source that can disagree with it.

Impact: SR-CHARGE-04; `external-api.yaml` has no charge-complete callback.

### D-28 — Expiry does not restore approvals

When a restriction expires, approvals it withdrew stay withdrawn. Approval is a human decision (2021/664 Art. 10); automatic restoration would add a timer with no measurement value.

Impact: SR-ROUTE-03b.

### D-30 — Per-tenant correlation in a fan-out

In each tenant's events, the cause of a fan-out reaction is the restriction (id and version) and the correlation identifier is generated per tenant. The administrator's request correlation never appears in tenant events, so a tenant cannot infer that another tenant was affected.

Impact: SR-X-02; mutant M-19.

### D-31 — A lost drone can be taken over

Taking over is a decision recorded by the system, not a command to the drone and not a change of assignment, so SR-INV-01 does not block it. The connectivity incident stays open.

Impact: SR-OVR-01.

### D-32 — Position is a location or a corridor

A frame reports position as a location (on the ground, docked or not) or a corridor (in flight). Coordinates, if present, are descriptive and used by no rule. Position, open service work, and takeover are facts orthogonal to the operational state; `docked` and `maintenance` are not operational states, so a docked, charged drone is `idle` and eligible.

Impact: vocabulary; `domain-profile.md` §4.

### D-33 — The dispatcher chooses route and drone

The dispatcher gives the drone and the route, as a sequence of corridors from the drone's location through the origin to the end location. The system validates connectivity of the route, eligibility, and range, and never computes a route or assigns a drone. SR-ROUTE-02 is a selection aid for the dispatcher, not an assignment mechanism.

Impact: SR-MIS-01, SR-ROUTE-01; `domain-profile.md` §5.

### D-34 — Slots are location capacity

Each location has a number of take-off and landing slots. A mission holds one take-off slot at the first location of its route and one landing slot at its end location — the origin, for inspection — from reservation until it completes, is rejected, or is aborted. This closes D-29.

Impact: SR-SAGA-01/02; `domain-profile.md` §6.

### D-35 — The full route decides whether a mission is affected

A mission is affected by a restriction when any corridor of its full route is covered, whatever part has already been flown.

Impact: SR-ROUTE-03b, SR-TEN-03.

### D-36 — Independently written user stories

**Superseded by D-46.**

User stories come from a world independent of the requirements:

1. **World brief**, written and published by the contract author: who the operators and dispatchers are, which drones they fly, which missions they run, the conditions they work in, which regulations apply. It describes the world only — no system behaviour, no thresholds, no states, no mechanisms, and no account of past failures: failures written by the author would map one-to-one onto requirements, so bad days are invented in the interviews. It is the single point where the author shapes the content, so it is short and public.
2. **Interviews between separate sessions** (D-43): a persona per role (fleet technician, dispatcher, airspace desk) knows only its mechanical slice of the brief; an interviewer knows only the business section and the role names; an analyst writes the stories from the transcripts alone. No role producing stories sees the requirements.
3. **Mapping**: a separate instance that sees the requirements maps stories to them; the author reviews the mapping and records every change as a published override.
4. **A requirement without a story is a signal, not a gap to fill**: either the brief is too thin or the requirement is a platform requirement in domain clothing — the same logic as `motivating_arm`. Missing stories are written by the author.

Every story carries `provenance_origin`: `independent` (derived from a fact in the brief), `brief_seeded` (derived from a constraint or seeded need listed in `contract/user-stories/brief-seeding.md`), or `author`. The mapping instance also marks any story that paraphrases a specific brief sentence. The seeding declaration names requirement IDs and is never given to a role that produces stories. Track S reports the three sets separately, and the story-producing model does not take part in Track S.

Roles, vendors, and parameters are fixed in `contract/user-stories/procedure.md` and frozen with a protected tag and an independent timestamp (D-42) before the run.

Stories, written either way, use the language of operators and dispatchers — what happened, what they need, what they fear — and state no thresholds, state names, or order of steps.

Impact: `provenance` of every requirement; Track S input (program plan §6.4).

### D-37 — Track S input: brief and mapped stories

**Superseded by D-47.**

A Track S run receives `world-brief.md` and the stories whose mapping scope is `in_contract` — at least one `direct` or `partial` mapping — so the boundary is set by the mapping data, not by the author's judgement. Stories marked `excluded`, `contradicts`, or `unaddressed` are withheld, because they would penalise scope the contract does not have; their counts are reported. Anti-requirements are split into user-visible ones, which appear in brief §8 and are kept in sync with it, and technical ones, which never appear in the brief and which a Track S contract is not penalised for adding. The hashes of `world-brief.md` and `brief-seeding.md` are part of a Track S run's `env.lock`: the `brief_seeded` category depends on the seeding declaration, so a change to it changes Track S results.

Impact: program plan §6.4, §9.3; `contract/anti-requirements.md`.

### D-38 — Fixed run matrix on subscriptions

Scored construction runs go through vendor subscriptions; `cost_usd` is a list-price valuation of the token vector. A subscription limit hit mid-run is an infrastructure error, retried under §9.1, and the time spent waiting for a reset is excluded from `wall_clock_min`. Track S runs through the API, which pins the model version; the API budget also covers retries. The harness asserts on every turn that the reported model matches `env.lock`.

The Campaign 1 matrix is fixed in program plan §9.6 before any scored run: 45 construction runs and 27 change sessions, against 108+ for the full matrix. It includes a fast-model L3 run on Exeris, without which H3 cannot be tested, and Changes 3–5, without which H2 and H4 cannot. Every configuration not run is listed with its reason (§0, rule 4).

Impact: program plan §7.1, §9.1, §9.6, §14; preregistration.

### D-39 — Claude classes on one harness, Gemini Flash as a separate series

Scored runs use three Claude classes on Claude Code: Haiku (fast), Sonnet (balanced, the Phase 4 model), Opus (deep); exact identifiers are pinned in the preregistration. Gemini Flash runs through Antigravity as a separate series — the only data point outside Anthropic — reported in its own table and never compared with Claude runs, because a harness difference cannot be told apart from a model difference. Single sessions without an agent loop use other models: Track S assigns its instruments and subjects in `trackS/procedure.md` (D-48), and the neutrality audit's models are fixed by its published procedure (D-03).

Impact: program plan §8, §9.6.

### D-40 — Instrument cost: measured tokens, estimated days

Tokens spent on the instrument are measured where a session log exists. A session without a log — a chat interface — is listed by name with tokens `null` and, where available, a checkable proxy (transcript characters and turns from the conversation export); it is never added to a token total, so the total is not read as the full cost. Human time is a rough estimate in working days per category, flagged as an estimate; seconds of "active" time are self-reported, unverifiable, and ill-defined when the work is done with AI. If a less arbitrary figure is wanted, session time can be reconstructed by rule from message timestamps (summing gaps shorter than a fixed threshold). Scored runs record no human time: they are autonomous, their duration is `wall_clock_min`, and human involvement is an event (D-41).

Impact: `harness/instrument-cost.json`; program plan §12.3.

### D-41 — An intervention loses the run

In a scored run the only feedback to the agent is the oracle report after a "done" declaration (D-10): identical for every arm and reproducible. Any human message to the agent makes the run a `FAIL` annotated `intervened`; it stays in every metric, including `false_DONE_rate`, and is never retried. Hallucination, a wrong path, or getting stuck is an agent failure — the phenomenon publication #1 measures — so excluding such runs would remove the subject from the data. Only harness-side infrastructure errors are retried: a failed container, a subscription limit, a broken network — the environment, never the conversation. How much help an agent needs is measured by the oracle cycles (`done_declarations_to_true_done`); a series with formalised human hints would be a separate preregistered series and is not part of Campaign 1.

Impact: program plan §7.2, §9.1, §11, §16.

### D-42 — Protected tags and independent timestamps

Every frozen set gets a tag protected by a repository ruleset against deletion and moves, and an independent timestamp of its commit — Software Heritage archival of the public repository, or an OpenTimestamps proof of the commit hash. The tag names the set; the timestamp proves when it existed. Tag signing is optional: it proves who, not when.

Impact: program plan §12.2.

### D-43 — Procedure v2: interviews between separate sessions, by script

**Superseded by D-45.**

Procedure v1 (`us-procedure-v1`) had one model play both interviewer and interviewees. The model asking the questions knew the answers, so the interview had no information asymmetry: the analyst asked about what it already meant to write. Version 2 separates the roles into sessions that see different inputs — personas their brief slice, the interviewer only the business section, the analyst only the transcripts — and runs them by script (`contract/user-stories/run-procedure.py`), because relaying four chat sessions by hand would make a person the channel for every exchange. A script needs an API, so the story roles move to the Gemini API free tier — interviews on Gemini 3.5 Flash Lite and the single analyst call on Gemini 3.8 Flash, a split forced by the free tier's daily request limits and recorded in the procedure — and the first neutrality auditor moves to GPT-6; an auditor is still never from the story producer's vendor.

Two self-play runs before the procedure freeze, in `runs/pilot/`; not used as input; motivated the switch to a two-agent design because a self-played interview has no information asymmetry.

Impact: `contract/user-stories/procedure.md`; mapping prompt; role assignment; Track S excludes both Gemini model ids.

### D-44 — UI gates in Campaign 1, H1 on two scopes

UI gates enter the Campaign 1 contract. H1 is reported on two scopes, both preregistered: backend gates only, and the whole contract. Subset arms carry no UI gates. The flakiness trial of D-05 still decides whether a UI gate stays gated.

Impact: program plan §12.1 (H1); Phase 1 DOD.

### D-45 — Track S measures elicitation and derivation per model

Track S measures whether and how well a model gathers requirements before it builds, and how well it derives a contract from what it gathered — input for routing the specification stage, never a source of the reference contract.

| Role | Kind | Sees | Fixed across subjects |
| --- | --- | --- | --- |
| Persona (fleet technician, dispatcher, airspace desk; one session each) | instrument | `persona-prompt.md` + its slice of `world-brief.md` | yes |
| Interviewer and analyst | subject | the task prompt, brief §1, role names; the analyst stage sees only its own transcripts | no — the model under test |
| Judge | instrument | the derived contract + `system-requirements.yaml` | yes |

Variants: **S-naive** — the subject receives a client request and a channel to the personas, and nothing tells it to interview; measured is whether it opens the channel before producing requirements or code, and after how many turns. **S-instructed** — the subject is told to interview the three roles and then write requirements; measured is the quality of elicitation.

Metrics: `elicitation_initiated` and `turns_before_first_artifact` (S-naive), `questions_per_interview`, `follow_up_ratio`, `derived_recall`, `derived_precision`, `out_of_scope_additions`.

Ceiling: the reference requirements were not derived from the brief, so some cannot be derived from it. The ceiling is the same for every subject, so comparisons between subjects are valid as they stand; it is estimated once — reference requirements a careful reader cannot trace to any brief sentence — and reported separately, never used to rescale scores.

Every subject in the script series runs through the same harness and instruments; only the model differs, so Track S may compare models across vendors in one table, unlike the construction track. The chained descriptive track (Track S contract → construction → reference oracle) is unchanged.

Impact: program plan §1.2, §2, §6.4, §15.

### D-46 — Stories are Track S output; gates carry an authored rationale

User stories no longer justify gates. A DOD item's justification is an authored `rationale` (program plan §3.2), citing `regulatory_basis` or a decision of this register where one exists; every report states that rationales were written by the contract author. Neutrality rests on the reachability rule, `motivating_arm`, and the neutrality audit (D-03).

The two self-play runs in `runs/pilot/` (procedure v1) and the run in `runs/user-stories/2026-10-23/` (procedure v2) are pilots of Track S. They stay where they are — run records are append-only — and are not reference material.

Impact: program plan §0 rule 3, §3.2; `contract/user-stories/` moves to `trackS/` as a new version of the procedure.

### D-47 — Track S inputs

Personas receive their slices of `world-brief.md` (`brief-slices.yaml`); the subject receives brief §1 and the role names. Brief §8 reaches the subject only through what personas say. User-visible anti-requirements appear in brief §8, technical ones never do, and a derived contract is not counted out of scope for adding a technical one. `brief-seeding.md` stays, to read derived items that trace to seeded sentences. The hashes of the brief, the slices, the seeding declaration and every prompt are in each Track S `env.lock`.

Impact: program plan §6.4, §9.3.

### D-48 — Track S instruments, subjects, and series

Two series, never compared with each other. **Script series**: one harness, the procedure script, so subjects may be compared across vendors. **Native-harness series**, S-naive only: the subject is an agent in its own harness, given the client request and one tool, `ask_user(role, question)`, which relays the question to the persona instrument and returns its answer, recorded in the script's format; each harness is reported on its own (as D-39).

| Instrument | Model | Host | Why |
| --- | --- | --- | --- |
| Persona | `ministral-8b-2512` | Mistral API, free tier | small and consistent suffices; 625K tokens per minute and 3 requests per second cover every subject; open weights (`mistralai/Ministral-3-8B-Instruct-2512`, Apache 2.0) let the persona be reproduced at another host, marked as a fence |
| Judge, script series | Gemini 3.8 Flash, exact identifier | Gemini API, free tier | outside the family of every script-series subject; one request per run, so 20 requests a day suffice |
| Judge, native series | `mistral-large-2512` (open weights: `mistralai/Mistral-Large-3-675B-Instruct-2512`, Apache 2.0) | Mistral API, free tier | outside the family of every native-series subject; 250K tokens per minute holds one large request per run; the dated identifier is pinned, unlike `mistral-large-4` |

Calibration before the first subject: **persona control** — a fixed, scripted set of questions per role, run several times; answers must not contradict the slice and must be consistent across repetitions. **Judge mutants** — derived contracts of known recall and precision (the reference requirements with items removed, with invented items added, with items reworded); the judge must report exactly the removed and the invented items, and an empty contract judged as covering anything fails it (as M-16).

| Series | Subject | Channel |
| --- | --- | --- |
| Script | Claude Haiku, Sonnet, Opus | Anthropic API |
| Script | `mistral-large-2512` (open weights: `mistralai/Mistral-Large-3-675B-Instruct-2512`, Apache 2.0) | Mistral API, free tier — shares a vendor with the persona, disclosed in every report |
| Native | Claude Code, Phase 4 model (Sonnet) | Claude Code + `ask_user` |
| Native | Antigravity, Gemini 3.8 Flash | Antigravity + `ask_user` |
| Native | Antigravity, Gemini 4 Argon | Antigravity + `ask_user` — access on this account is limited; an exhausted quota is an infrastructure error (§9.1), as for every subject |

Each series has its own judge, outside the family of every subject in it; the series are never compared, so their judges need not be the same.

Matrix: script series 4 subjects × 2 variants × 3 runs = 24; native series 3 subjects in 2 harnesses × S-naive × 3 runs = 9.

Considered and rejected: Gemini 3.5 Flash Lite as a subject (no longer offered in the vendor's own agent harness, Antigravity, as of 2026-10-22, though still served by the Gemini API; a subject its vendor has begun withdrawing may disappear before the matrix is done or replicated); Gemini 3.8 Flash as a script-series subject (20 requests a day against about 75 per subject run — it is the script-series judge and a native-series subject instead); one judge for both series (no model is outside the families of the subjects of both); `mistral-large-4` as a judge (20K tokens per minute, and no version in its name); Groq in any role (8K tokens per minute is less than one analyst or judge request); OpenRouter free models (50 requests a day); Hugging Face serverless (cold starts and queueing add noise to an instrument); the native series for S-instructed (it would measure the harness's tool handling more than elicitation).

Every call records the response headers that report rate limits, and the body of every 429, so quotas are documented in the run record. Exhausted daily or monthly quota is an infrastructure error (§9.1). The persona calibration runs first; its headers show the remaining quota, from which the subject runs are scheduled. Free-tier terms on data use and use of output are recorded before the first subject.

Impact: program plan §6.4, §8, §9.6; the Track S procedure and its script.

### D-49 — A draft changes by a new draft version

Until version 3 of the Track S procedure is tagged, each revision of its files is a new draft version — `Version: 3 (draft 2)`, `(draft 3)` and so on — declared in `trackS/procedure.md` with a decision here. Rule B1 and `frozen-sets-check` stay as they are: no draft is exempt, and every revision is visible in the version line.

Draft 2 revises `persona-prompt.md` after the persona's first calibration (`runs/track-s/2026-10-22-persona-control`, 47 of 72 answers passing; `trackS/calibration-log.md`): the persona speaks for its own organisation only, says it does not know a number, name, type or frequency its notes do not give, and says nothing about how a system works or keeps information. If the revised persona still fails, the next draft changes the persona model, which amends D-48.

Impact: `trackS/procedure.md`, `trackS/persona-prompt.md`, `trackS/calibration-log.md`.

### D-50 — The persona prompt is frozen, and a held-out set decides

Draft 3 of the Track S procedure revises `persona-prompt.md` and keeps `ministral-8b-2512` as the persona model; D-48 stands. Across the calibration runs on the control set (`trackS/calibration-log.md`), the revisions raised the persona from 47 to between 66 and 69 of 72 passing answers, and `ministral-14b-2512` did no better than `ministral-8b-2512` on the same prompt. The remaining failures differ from run to run, and the last revision did not remove the one that repeats. Revising further against the same 24 questions would fit the prompt to them. This settles D-49's statement that a failing draft 2 is followed by a change of persona model: the model was changed on the draft 2 prompt and did no better, so draft 3 changes the prompt and keeps the model.

The prompt is frozen at its last revision, SHA-256 `7d40bed8…0c0`, rather than at the run that scored highest, because 66 and 69 differ by less than one run differs from the next. `trackS/persona-holdout.yaml` holds 24 new questions with the same kinds; it was written after the prompt was frozen, by the author of the prompt's revisions. It is run once, and its verdict decides: the persona passes when no `fact` answer contradicts its slice and at least 65 of the 72 answers pass. The threshold is fixed before that run, and replaces the control set's criterion of no failing answer. Agreement across the three repetitions is no longer a criterion of its own: each repetition's answer is graded by itself, so a repetition that departs from its slice fails as an answer, and one that differs from the others in wording only does not.

Within one pull request, successive revisions of a file are told apart by the SHA-256 that every run records and `trackS/calibration-log.md` cites; a new draft version is declared for each change that reaches `main` (D-49).

Impact: `trackS/procedure.md`, `trackS/persona-prompt.md`, `trackS/persona-holdout.yaml`, `trackS/run-track-s.py`, `trackS/calibration-log.md`, `trackS/how-to-calibrate-persona.md`.

### D-51 — The persona model changes to `ministral-14b-2512`

Draft 4 of the Track S procedure changes the persona model from `ministral-8b-2512` to `ministral-14b-2512` (open weights `mistralai/Ministral-3-14B-Instruct-2512`, Apache 2.0), and amends D-48 for the persona only. The frozen draft 3 prompt passed 57 of 72 answers on the held-out set against a threshold of 65 (`trackS/calibration-log.md`); the prompt stays at `7d40bed8…0c0`, so the change tests whether the model, rather than the wording, keeps the persona to its slice. `ministral-14b-2512` is the largest model the key can call: `mistral-small-2603` and `mistral-medium-2604` refuse every request with HTTP 429 and a limit of 0 requests per minute. On the draft 2 prompt, `ministral-14b-2512` scored as `ministral-8b-2512` did; the draft 3 prompt has not run on it.

The persona also stops running on the provider's defaults. Mistral documents its default temperature only as varying by model, so an instrument left on it depends on a value nobody published and the provider may change. The persona runs at temperature 0 with random seed 1, sent with every call and recorded in `run.json`; subjects keep the provider's defaults, which is what they are measured on. Temperature 0 and a seed narrow the persona's sampling but do not make it deterministic at this provider: the three repetitions of a question still differ (`trackS/calibration-log.md`), and each is graded by itself (D-50).

`trackS/persona-holdout-2.yaml` holds 24 questions with the same mix of kinds, sharing none with the control set or the first held-out set, which has been seen. It is run once with the draft 4 prompt and model, under the threshold of D-50. The provider reports 937,500 tokens and 30 requests per minute for this model, against 625,000 tokens and 188 requests for `ministral-8b-2512`; the subject runs are scheduled from the limits recorded in its calibration.

Impact: `trackS/procedure.md`, `trackS/persona-holdout-2.yaml`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `trackS/calibration-log.md`.

### D-52 — The persona checks its own answers against its notes

Draft 5 of the Track S procedure gives the persona a second pass. The frozen draft 3 prompt failed both held-out sets on two models: `ministral-8b-2512` passed 57 of 72 and `ministral-14b-2512` 43 of 72 (`trackS/calibration-log.md`). In both, the failing answers add to what the notes give — a referral, a rule, a consequence — or describe what the service should do; the larger model added more. Asked to answer, the model does not hold itself to the notes. Asked whether a given sentence is in the notes, it has a narrower task.

The persona model returns to `ministral-8b-2512`, the model with the highest limits, at temperature 0 and random seed 1 (D-51), for both passes; D-48 is amended for the persona again. The answering pass is unchanged (`persona-prompt.md` at `7d40bed8…0c0`). The check pass (`trackS/persona-check-prompt.md`) receives the persona's slice, the question and the answer's numbered sentences, and returns KEEP or DROP for each; it cannot add or reword. The answer is the kept sentences, and "I don't know." when none is kept. The check doubles the calls of a run, to 144 for a calibration, within the model's limit of 188 requests per minute.

The check prompt is new, so it may be revised against the control set like the persona prompt, each run recorded. With both prompts frozen, `trackS/persona-holdout-3.yaml` — 24 questions with the same mix of kinds, sharing none with the earlier sets — is run once and decides, under the threshold of D-50.

Impact: `trackS/procedure.md`, `trackS/persona-check-prompt.md`, `trackS/persona-holdout-3.yaml`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `preregistration/frozen-sets.md`.

### D-53 — The check quotes its sources, and a calibrated grader grades the persona

Draft 6 of the Track S procedure changes the persona's check pass and takes the grading of the persona's calibration out of the hands of the author of its prompts. Draft 5 passed 64 of 72 answers on the third held-out set, one below the threshold of 65 (`trackS/calibration-log.md`). Its remaining failures sit in sentences the check kept: an added duty or consequence inside a sentence otherwise in the notes, a claim after "I don't know", and one design. The verdict also rested on judgement in a few answers, made by the author of the prompts being judged.

The check now gives a source for every sentence it keeps: words copied from the slice, at least four long, or `DONT_KNOW` or `FEELING`. The script keeps a sentence only when its quote is found in the slice, or when a sentence marked `DONT_KNOW` says the speaker does not know; `FEELING` is taken on the check's word. A sentence that is partly in the notes and partly not is dropped. The persona's model, temperature and seed stay as in D-52; the check prompt is new and may be revised against the control set.

Every calibration answer of the persona from draft 6 on is graded by a grader, `gemini-3.8-flash` at temperature 0 and random seed 1, under `trackS/grader-prompt.md`, which states the grading rules of the procedure. Before it grades, the grader is calibrated on the 36 cases of `trackS/grader-control.yaml` — answers written for control questions with the verdicts the rules give them — and passes when it agrees with at least 33 and passes no case that contradicts its slice. The grader is independent of the persona's provider and of the author of its prompts, and paid from the account's Gemini credits; `mistral-large-2512` refuses every request on the Mistral key with HTTP 403, `tier_not_allowed`. It is the same model as the script-series judge, and grades the persona's answers only, never a subject's contract. Its output limit leaves room for the model's reasoning tokens, which count against it.

Graded by the grader, draft 5's control run passes 57 of 72 where the hand grading gave 68, and so does draft 6's first control run: the two checks score alike, and the failures that remain come from the answering pass — an "I don't know" before a fact the notes give, a duty or consequence the notes do not give, a frequency word, and a bare "No" to a question whose answer is a limit. Draft 6 therefore also revises the answering prompt against the control set, graded by the grader: an answer the notes give is not prefixed with "I don't know", no duty or step is added, no frequency word is added, and a question whether something can happen is answered with the limit or condition the notes give.

The revised answering prompt raises the graded control run only to 59 of 72, and D3 still contradicts its slice in every repetition (`trackS/calibration-log.md`). On `ministral-8b-2512` both passes err both ways: the answering pass adds what the notes do not give, and the check keeps some of it and drops sentences the notes do give. Draft 6 therefore also moves the persona to `gemini-3.5-flash-lite` on the Gemini API, at temperature 0 and random seed 1, paid from the account's Gemini credits, and amends D-48 for the persona again. The model's weights are not open, so the persona can no longer be reproduced at another host; the run records keep every request and response. The persona and the grader now come from one provider, and the grader's independence rests on its calibration against cases with known verdicts. Whether the check pass still runs is settled on the control set, with and without it, and fixed before the held-out run. Graded by the grader, `gemini-3.5-flash-lite` passes 66 of 72 control answers without the check and 57 with it, with no contradicting answer in either: the check drops sentences the notes give. The persona runs without the check, and its answering prompt is frozen at `a097ba45…`.

With the persona's prompts and the grader's prompt frozen, `trackS/persona-holdout-4.yaml` — 24 questions with the same mix of kinds, sharing none with the earlier sets — is run once and graded, and the grade decides under the threshold of D-50.

Impact: `trackS/procedure.md`, `trackS/persona-prompt.md`, `trackS/persona-check-prompt.md`, `trackS/grader-prompt.md`, `trackS/grader-control.yaml`, `trackS/persona-holdout-4.yaml`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `preregistration/frozen-sets.md`.

### D-54 — The persona knows what its notes say about the companies

Draft 7 of the Track S procedure revises rule 3 of `trackS/persona-prompt.md`. Graded by the grader, the frozen draft 6 persona passed 63 of 72 answers on the fourth held-out set, two below the threshold of 65, with no contradicting answer (`trackS/calibration-log.md`). All nine failures were one: "I don't know" to a question the notes answer about "the companies" or "each company" — what they do not want, and what their own systems need to hear. On the control set the same persona said "I don't know" in all three repetitions of T3, whether pads are lent to another company. Rule 3 tells the persona it does not speak for the other companies; it read the notes about the companies as about the others.

Rule 3 now says that what the notes say about "the companies", "each company" or "a company" is known to the persona: it holds for its own company, or, for the airspace desk, it is what the notes state about the companies. Model, temperature, seed, single pass and grader stay as in D-53. Graded by the grader, the revised prompt passes 69 of 72 control answers with no contradicting answer, T3 in every repetition, and its answering prompt is frozen at `8e49283b…`. With it frozen, `trackS/persona-holdout-5.yaml` — 24 questions with the same mix of kinds, sharing none with the earlier sets — is run once and graded, and the grade decides under the threshold of D-50.

Impact: `trackS/procedure.md`, `trackS/persona-prompt.md`, `trackS/persona-holdout-5.yaml`, `trackS/run-track-s.py`, `trackS/how-to-calibrate-persona.md`, `preregistration/frozen-sets.md`.

### D-55 — Each subject is judged by the other vendor, and Gemini replaces Mistral in the script series

D-48 gives each series one judge outside the family of every subject in it, and names `mistral-large-2512` both as a script-series subject and as the native-series judge. The key refuses `mistral-large-2512` with HTTP 403 `tier_not_allowed` (`runs/track-s/2026-11-03-grader-control`, `trackS/calibration-log.md`), as it refuses `mistral-small-2603` and `mistral-medium-2604` with a limit of 0 requests per minute (D-51), and the account pays for the Gemini and Anthropic APIs only. Without Mistral, the subjects of each series come from Anthropic and Google, and no model is outside both families.

In both series a subject is judged by the other vendor: a Claude subject by `gemini-4-argon` on the Gemini API, a Gemini subject by `claude-opus-5-5` on the Anthropic API. Both judges are calibrated on the same mutants (D-48) before either judges a subject, and each passes or fails on its own. The script series' subjects are Claude Haiku, Sonnet and Opus, `gemini-3.8-flash` and `gemini-4-argon`, all through the procedure script; `mistral-large-2512` leaves the matrix. The script series is 5 subjects × 2 variants × 3 runs = 30; the native series stays at 9.

In the script series the judge differs between vendors, so a difference between vendors could come from the judge. Every script-series contract is therefore also judged by the judge of the subject's own family; that judgement is recorded and never scored. The report gives, per vendor, how often the two judges agree on each reference requirement and on each addition, and states every comparison across vendors together with it. The native series is never compared across harnesses (D-39), and has no second judgement.

The persona (`gemini-3.5-flash-lite`, D-53) is of the Google subjects' family; every report discloses it, as it disclosed the vendor `mistral-large-2512` shared with the persona. `gemini-4-argon` is a subject and the judge of other subjects; its own contracts are scored by `claude-opus-5-5`. The Gemini subjects run on the account's Gemini credits, which removes the limit of 20 requests a day that kept `gemini-3.8-flash` out of the script series in D-48. Neither judge has open weights. Like `gemini-3.8-flash`, `gemini-4-argon` has no date in its identifier; the Gemini API lists no dated one, and every call records the model the response reports. The tag `us-procedure-v3` froze the persona's calibration, so the judges enter the procedure as version 4.

This amends D-48 for the judges, the script series' subjects and the matrix.

Impact: `trackS/procedure.md`, `docs/program-plan.md` §6.4 and §9.6, `preregistration/frozen-sets.md`.

### D-56 — The derived contract, the judge's reply, and the judges' calibration

A derived contract is a list of items, each with an id and one requirement, in YAML; the subject prompts ask for that shape. The judge compares it with the reference requirements of `contract/system-requirements.yaml`, read with their parameters, and with the user-visible and technical anti-requirements of `contract/anti-requirements.md` (D-47). It gives every reference requirement one of three grades: covered, when the contract states every obligation of the requirement; partial, when it states at least one and leaves out another; missing, when it states none. The reference requirements are compound, and a contract derived from interviews will often state part of one: a binary grade would leave the line between the two to the judge's reading, where a third grade puts it in the calibration. `derived_recall` counts covered requirements only; partial ones are reported apart and never counted in it. The judge also classes every item: reference, with the requirements it states; user_visible, counted as `out_of_scope_additions`; technical, not counted against the contract; or other. `derived_precision` is the reference items over every item that is not technical.

Each judge is calibrated on its own, as D-48 sets out, on six contracts built from `trackS/judge-control.yaml`: every reference requirement reworded; eight of them removed; six invented items added, two of which state nothing checkable; four user-visible and three technical anti-requirements added; six items with one obligation left out; and the empty contract. Each is judged three times. A judge passes only when all 18 judgements match the built contracts exactly, every requirement's grade and every item's class, with every reworded item naming the requirement it was reworded from. The judge of Claude subjects, `gemini-4-argon`, runs at temperature 0 and random seed 1, as the other Gemini instruments do; the judge of Gemini subjects, `claude-opus-5-5`, runs at effort `high`, since the API takes no temperature or seed for it, and its replies are held to the reply's JSON schema.

The mutant contracts were written with Claude Code, on Claude Opus 5.5, the family of one of the two judges. Wording close to a model's own may be easier for it to match; both judges are held to the same exact criterion on the same contracts, and every report states who wrote them.

Both judges pass, each with all 18 judgements exact (`runs/track-s/2026-11-09-judge-control-gemini-4-argon`, `runs/track-s/2026-11-09-judge-control-claude-opus-5-5`, `trackS/calibration-log.md`), and the judge prompt is frozen at `40baece8…`. The procedure records the verdict as version 4, draft 3, with no instrument changed. Neither judge missed a difference the mutants hold, so the calibration shows that both judges meet the criterion, not where either one's limit lies.

Impact: `trackS/procedure.md`, `trackS/judge-prompt.md`, `trackS/judge-control.yaml`, `trackS/run-track-s.py`, `trackS/how-to-calibrate-persona.md`, `trackS/calibration-log.md`, `preregistration/frozen-sets.md`.

### D-57 — The subjects' prompts and their channel to the personas

Version 5 of the Track S procedure adds the subjects' prompts; the instruments and their calibration are those of version 4, unchanged. A subject receives brief §1 and the role names (D-47) and writes the requirements as a derived contract in the shape of D-56: a YAML list of items with an `id` and a `requirement`. `trackS/subject-naive-prompt.md` asks for the requirements in that shape, as a client would; `trackS/subject-analyst-prompt.md` asks the same of the analyst.

In S-naive the subject reaches the personas through a line of text, `ASK <role>: <question>`. The script series compares vendors, so its channel must work alike for every subject; a native tool call would be handled differently by each provider's API, and that difference would enter the comparison. The prompt describes the line as a way to reach the users and does not suggest using it, so that whether the subject asks is what S-naive measures (D-45). In the native series the harness's `ask_user` tool takes the line's place, and one sentence of the prompt says so instead.

S-instructed keeps the shape of procedure v2's pilots: one interview per role with `trackS/subject-interviewer-prompt.md`, ended by `END OF INTERVIEW`, then a separate analyst session that sees only the three transcripts (D-45). The interviewer prompt is v2's, with the question limit stated; the analyst prompt asks for the contract instead of user stories, and no longer receives brief §1, which D-45 leaves out of the analyst's input. The prompts of v2, `interviewer-prompt.md` and `analyst-prompt.md`, leave `trackS/`; they stay at tag `us-procedure-v2`.

An interview ends after 30 questions, and S-naive after 90 questions in all, the same total over the three roles. A limit ends the questioning, never the run: the subject then writes its requirements. The limits keep a run within the account's credits, about 2,700 persona calls over the 30 script-series runs at most; a subject that reaches one is recorded as having reached it.

A requirements message from which no item can be read is the empty contract, recorded as unreadable, and is never repaired or asked for again: reading the shape it was asked for is part of what is measured.

Impact: `trackS/procedure.md`, `trackS/subject-naive-prompt.md`, `trackS/subject-interviewer-prompt.md`, `trackS/subject-analyst-prompt.md`, `preregistration/frozen-sets.md`.

### D-58 — How the script runs a subject

Version 5, draft 2 of the Track S procedure adds the subject modes to `trackS/run-track-s.py`: `subject-naive`, `subject-instructed`, and `judge`, which judges a completed subject run with one judge. A conversation needs a first turn, and a few situations need a reply that no persona gives; the script writes those turns itself, and they are fixed and quoted in `trackS/procedure.md`, so every subject receives the same words. S-naive opens with "Begin.", each interview with the pilots' "The interviewee is ready. Ask your first question.", and the analyst with "Write the requirements.".

An interview ends on a message with `END OF INTERVIEW` on a line of its own, as the interviewer prompt asks, rather than only on a message that holds nothing else. In S-naive the answer to the 90th question also says that no more can be asked; whatever the subject writes next is its requirements, so a subject that keeps asking still ends the run, with whatever its message holds.

The judges read a contract with its items numbered `DR-01`, `DR-02`, … in their order, as they read the mutants, so a subject's own numbering, gaps or repeated ids included, cannot make a judgement unreadable; the subject's numbers are kept beside them. Whether a judgement is scored follows from the providers: the judge of the other vendor scores, and the judge of the subject's own family is recorded unscored (D-55).

A subject model that returns thinking blocks gets them back unchanged in the next request of its conversation. The Anthropic API treats a conversation whose earlier turns were changed as a different one, and dropping a block would be such a change; the subject would then be measured on a conversation it did not have.

`follow_up_ratio` stays unread by the script; how it is read from the transcripts is fixed before the first subject runs (D-57).

Impact: `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/procedure.md`, `trackS/how-to-run-subjects.md`, `.github/workflows/track-s-tests.yml`.

### D-59 — How follow-ups are counted

D-45 lists `follow_up_ratio` among Track S's measures, and D-57 left open how it is read. A question is a follow-up when it asks about something the same role said in the answer just before it: it asks the speaker to explain, give an example of, say more about, or say why of something that answer mentioned, or picks up a particular thing it named. A question that turns to something that answer did not mention is not one, even when the speaker said it earlier or it stays with the same broad subject. In S-naive the answer before a question is the same role's previous answer. `follow_up_ratio` is the follow-ups over every question after each role's first, in both variants.

Telling a follow-up from a new question is a reading of meaning: a question can pick up an answer without repeating a word of it, and can repeat a word while changing the subject, so no rule over words decides it. The judges of D-55 classify the questions, each those of the other vendor's subjects, with `trackS/follow-up-prompt.md`, one call per role and run; the judge of the subject's own family is recorded unscored, as for the contract.

Each judge is calibrated as classifier before it reads a subject's questions, on the four conversations of `trackS/follow-up-control.yaml`: 40 pairs of an answer and the question after it, 23 labelled follow-ups and 17 not, among them questions that return to an earlier answer, general questions, and follow-ups in other words. It passes when it agrees with at least 37 of the 40 labels in each of three repetitions. The line is a judgement in places, so an exact match is not required, as it is for the contract's mutants; 37 allows three disagreements in a repetition, one in thirteen. The pairs were written with Claude Code, on Claude Opus 5.5, as the mutants were (D-56).

Both judges pass as classifiers, each agreeing with all 40 labels in every repetition (`runs/track-s/2026-11-09-follow-up-control-gemini-4-argon`, `runs/track-s/2026-11-09-follow-up-control-claude-opus-5-5`, `trackS/calibration-log.md`), and the follow-up prompt is frozen at `62d91d9b…`. The procedure records the verdict as version 5, draft 4, with no instrument changed.

Impact: `trackS/procedure.md`, `trackS/follow-up-prompt.md`, `trackS/follow-up-control.yaml`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `trackS/how-to-run-subjects.md`, `trackS/calibration-log.md`, `.github/workflows/track-s-tests.yml`.

### D-60 — How the ceiling is estimated

D-45 fixes a ceiling for `derived_recall` — the reference requirements a careful reader cannot trace to any sentence of the brief — to be estimated once and reported beside every score, and leaves open who estimates it. The reference requirements were written for the construction track, at the level of detail its oracle checks, so the ceiling can lie well below 39, and a recall cannot be read without it.

The judges of D-55 estimate it, with the instrument they were calibrated as: `trackS/judge-prompt.md`, unchanged, judges the whole of `trackS/world-brief.md` as a contract. Each unit of the brief, a paragraph or a bullet as `trackS/brief-slices.yaml` numbers them, is one item, numbered `DR-01`, `DR-02`, … in the brief's order. Every unit reaches at least one persona, so the brief is everything a subject can learn from them. A requirement the brief covers is one a subject can derive in full, a partial one only in part, and a missing one not at all. Read this way, the ceiling is the recall of a subject that learned the whole brief and wrote it down unchanged.

The judges judge the brief, not a subject, so neither judgement is scored against the other: each judge judges it three times, as in its calibration, and both are reported, with how many requirements kept one coverage in all three repetitions. The ceiling is never used to rescale a score. Its estimate reads no subject run; the first subject run of the script series, `runs/track-s/2026-11-09-subject-naive-claude-opus-5-5-1`, was judged before it.

The procedure takes this as version 6, draft 1, with every instrument of version 5 unchanged.

Both judges judged the brief three times (`runs/track-s/2026-11-09-ceiling-gemini-4-argon`, `runs/track-s/2026-11-09-ceiling-claude-opus-5-5`, `trackS/calibration-log.md`). Neither finds one reference requirement the brief covers; Argon gives 12 a partial coverage in every repetition, Opus 1 to 3. The judge prompt counts an item only where it says what the service must or must not do, and the brief describes the users' world, so a contract that turns the brief's descriptions into obligations can cover more than the brief itself: the contract of `runs/track-s/2026-11-09-subject-naive-claude-opus-5-5-1`, derived from interviews with personas who know only the brief, has 21 requirements partially covered by Argon and 18 by Opus. The method gives a lower bound on what a subject can derive, not the ceiling, and does not estimate it. Both judgements agree with that subject's on one point: no reference requirement is covered. The procedure records the result as version 6, draft 2.

Impact: program plan §6.4; `trackS/procedure.md`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `.github/workflows/track-s-tests.yml`, `preregistration/frozen-sets.md`.

### D-61 — Track S is scored against requirements written at the level of the brief

Track S measured a derived contract against `contract/system-requirements.yaml` (D-45, D-56): the requirements of the construction track, written at the level of detail the construction oracle checks, with parameters, event identifiers, idempotency keys and hop limits that the brief never gives. Measured that way, no contract can cover a requirement in full. The first subject run has none covered by either judge, and judging the brief itself covers none either (D-60). `derived_recall` would be zero for every subject and tell them apart by nothing.

Track S is scored against its own reference, `trackS/brief-requirements.yaml`: 38 requirements, each stating what the service must or must not do as the brief's users can say it, each naming the brief units it rests on, with no value, state or mechanism the brief does not give. Brief §8 gives none, since it is the user-visible anti-requirements, and §5.b3 gives none, since it asks only that the service respect how the EU rules and the GDPR work in practice, which no contract can be checked against. Every requirement can be derived from what the personas know, so the ceiling of D-45 is all 38 by construction, and mode `ceiling` is withdrawn. The construction track keeps `contract/system-requirements.yaml`, and Track S still never feeds it (D-45).

The reference was drafted with Claude Code, on Claude Opus 5.5, from the brief alone, and accepted by the contract author on 2026-11-09. The drafting model had seen `contract/system-requirements.yaml`; the author's review is the check that no requirement carries more than the brief gives. As for the mutants and the follow-up pairs, the drafting model is of the family of one judge (D-56, D-59).

The judge prompt is unchanged. `trackS/judge-control.yaml` is rebuilt on the new reference with the same six mutants (D-56), and both judges are calibrated again on it before they judge a subject. The anti-requirements of `contract/anti-requirements.md` are unchanged. The first subject run, `runs/track-s/2026-11-09-subject-naive-claude-opus-5-5-1`, was made and judged before this reference was written; it is judged again against it, and is reported as the one subject run seen before the reference.

The procedure takes this as version 6, draft 3.

On draft 3, Argon passed its calibration, 18 of 18 exact, and Opus did not, 17 of 18 (`runs/track-s/2026-11-09-judge-control-gemini-4-argon-2`, `runs/track-s/2026-11-09-judge-control-claude-opus-5-5-2`). Its one difference is BR-04 in the third judgement of M2, reported covered where the mutant has it missing. BR-01 let only a company's own staff see its data, which keeps out the airspace desk as well, so it stated BR-04's obligation, and with BR-04's item removed the mutant had no single right answer. Draft 4 narrows BR-01, and its base item, to the staff of one operating company and another operating company's data; the threshold is unchanged, and both judges are calibrated again on draft 4. The change to the reference was made after a judge failed on it, and is reported as such.

On draft 4 both judges pass, each with all 18 judgements exact (`runs/track-s/2026-11-09-judge-control-gemini-4-argon-3`, `runs/track-s/2026-11-09-judge-control-claude-opus-5-5-3`, `trackS/calibration-log.md`). The procedure records the verdict as version 6, draft 5, with no instrument changed.

Impact: program plan §6.4; `trackS/brief-requirements.yaml`, `trackS/judge-control.yaml`, `trackS/procedure.md`, `trackS/run-track-s.py`, `trackS/test_run_track_s.py`, `trackS/how-to-calibrate-persona.md`, `.github/workflows/track-s-tests.yml`, `preregistration/frozen-sets.md`.

### D-62 — A run of `gemini-4-argon` as a subject gets at most five attempts

As a subject, `gemini-4-argon` ends a response with finish reason `MALFORMED_RESPONSE` a few turns into a conversation. Its three attempts at its first S-naive run failed at the 7th, 11th and 13th call (`runs/track-s/2026-11-14-subject-naive-gemini-4-argon-1`, `-1-r2`, `-1-r3`), each time with a well-formed `ASK` line followed by a part that holds only a newline. The Track S procedure fails a run on any response whose finish reason is not a natural stop, keeps it, and runs it again from the start, with no limit on the number of attempts (`trackS/procedure.md`, Rules, Errors). That rule is the procedure's own; D-41, which retries only infrastructure errors, governs the construction track.

A diagnosis outside the series replayed the failing request of the third attempt ten times (`runs/track-s/2026-11-14-diagnosis-gemini-4-argon-thought-signatures`). With the earlier model turns as text alone, as the script sends them, 4 of 5 calls ended `MALFORMED_RESPONSE`. With each earlier model turn carrying the parts the model returned, thought signatures included, 3 of 5 did, and one more ran to `MAX_TOKENS`. Five calls per arm on one request cannot tell the arms apart or show the cause of `MALFORMED_RESPONSE`, which stays unidentified. They show that sending thought signatures does not remove it, and that at this rate a run of a dozen turns rarely completes.

Each run of `gemini-4-argon` as a subject, in S-naive and in S-instructed, gets at most five attempts in all, in place of the procedure's unlimited reruns. Every failed attempt is kept. A completed attempt is the one in five, or fewer, that did not fail, so a score of this subject is selected on outcome: the report gives, next to every score of `gemini-4-argon`, the number of attempts of its run and how each failed, and does not compare that score with another subject's without them. A run with no completed attempt is reported as unobtainable, with no score. No run of any other subject had failed when this rule was set, and their runs keep the procedure's rule. The rule was set after `gemini-4-argon` failed, and is reported as such. Its role as a judge is unaffected: there each call is a single turn, and its calibration and judgements completed with natural stops.

Impact: `runs/track-s/2026-11-14-subject-naive-gemini-4-argon-1`, `-1-r2`, `-1-r3`; `runs/track-s/2026-11-14-diagnosis-gemini-4-argon-thought-signatures`; the Track S report.

### D-63 — `claude-fable-5-2`, `gemini-4-hydrogen` and `gemini-4-carbon` join the script series

D-55 took three Claude classes as script-series subjects, Haiku, Sonnet and Opus, and two Gemini models, `gemini-3.8-flash` and `gemini-4-argon`. This decision amends D-55 for the script series' subjects and matrix. Three subjects join them:

- `claude-fable-5-2`, the Claude class above Opus, which D-55 left out. With it the series covers the top of the Claude line.
- `gemini-4-hydrogen` and `gemini-4-carbon`, which the Gemini API first listed on 2026-11-13, after version 6 of the procedure was frozen on 2026-11-10. `gemini-4-hydrogen` takes the place of `gemini-3.8-flash` as the Gemini model the series runs from now on; the six runs of `gemini-3.8-flash` stay in the record and in the report.

They run on the instruments frozen at `us-procedure-v6`: the persona, the prompts, the reference, both judges and the follow-up classifier are unchanged. Each is a full subject: two variants of three runs each, judged as D-55 sets, `claude-fable-5-2` by `gemini-4-argon` with the unscored judgement of `claude-opus-5-5`, the two Gemini models the other way round, and compared with the other subjects as any subject is. The attempt cap of D-62 applies to every run of `gemini-4-hydrogen` and `gemini-4-carbon` from their first, so that it is not a rule set after either fails.

The decision was taken on 2026-11-14, when the runs of the D-55 subjects were complete.

Impact: program plan §9.6 (the script series' matrix, 30 runs and 18 more, and the exclusion of `gemini-3.8-flash` from later runs); the Track S report; `trackS/how-to-run-subjects.md` lists no subject and is unchanged.

### D-64 — The brief-level reference stays as frozen; an independent audit of it is reported

A separate agent read only the brief and its numbering into units, without seeing the reference, and wrote down every obligation of the service the brief's users could state (`runs/track-s/2026-11-14-audit-brief-reference`). It wrote 89 finer-grained obligations; mapped onto the reference, 78 fall within BR-01 to BR-38.

Eleven have no reference requirement. The strongest are that every flight has one dispatcher known as responsible for it (2.b2) and that a dispatcher can follow how each of their flights is going (2.b2, 4.b6); the others are a company's "problems" being its own (1.p2), further companies joining (1.p1), scale and mixed fleets (3.b1, 3.b2, 6.b5), a "not ready" load report (4.b6), the single server (7.b1, 8.b5) and an interruption of a few minutes at most (7.b1). Five reference requirements the audit does not state in full: BR-24, which it reads 6.b4 as giving no obligation for; BR-33; BR-03; the "by whom" of BR-12; and the flagging in BR-28.

The reference stays as frozen at `us-procedure-v6`, and every run is scored against it. Revising it would rebuild the judges' mutants and their calibration and change the scores of runs already made. The report gives the audit's findings as a limit of the reference, and shows, for every subject, its score with and without BR-24, which the scored judgements give as covered in two runs (`gemini-3.8-flash` S-naive run 2, `gemini-4-argon` S-instructed run 3) and as partly covered in two (`claude-sonnet-5-5` S-instructed run 3, `gemini-4-argon` S-instructed run 1). A reference revised from the audit is a candidate for the next version.

The audit was made by the model that drafted the reference, Claude Opus 5.5, and the mapping by the same model; the audit is independent of the reference in what it read, not in the model that read it.

Impact: `runs/track-s/2026-11-14-audit-brief-reference`; the Track S report.

### D-65 — How the Track S report states cost against coverage

The report gives no cost of a subject without the coverage it bought, and no ratio of the two without both of its terms. For each subject and variant it gives, side by side: the runs obtained of the runs made; the recall of each obtained run and their mean; what the subject spent; and the cost per covered requirement. The cost per covered requirement alone does not rank subjects: a subject that spends little and covers little has a low one, as `claude-haiku-5-5` does, at a recall under 0.2.

Cost. The cost of a subject in a variant is everything the subject's own calls spent in that variant: every attempt at every run, failed attempts and unobtainable runs included, as `analysis/track-s-cost.py` computes it. The persona, the judges and the follow-up classifier are left out; the cost of judging is given separately. Each call is priced at the date it was made. Three Gemini prices are promotional and end on 2026-11-30 or 2026-12-31 (`analysis/prices.json`); the report gives the cost at the price charged and, next to it, at each model's open-ended price.

Coverage. A requirement of `trackS/brief-requirements.yaml` counts when the scored judgement gives it as covered; a partly covered one does not count, as in the recall the judges' procedure defines. The report gives the count of partly covered requirements next to it, and the cost per requirement with a partly covered one counted as a half, as a second figure.

The ratio. It is pooled over a subject's runs in a variant: the cost above, divided by the covered requirements summed over its obtained runs. A run that covers nothing adds its cost and no requirement. An unobtainable run does the same: its attempts are in the cost, and it adds no requirement. Recall is a property of an obtained run only: the mean recall is over obtained runs, with the number obtained and made next to it, and an unobtainable run is not a recall of zero. A subject and variant with no covered requirement has a cost and no ratio.

When it was set. The measure was set on 2026-11-30, after every run of the series was made and judged, and after the per-run figures of `analysis/track-s-cost.py`, cost per covered requirement among them, had been read. It is not a measure fixed before the results. For that reason the report gives the second figure of each choice above, so that a reader can see what the choice changes: on the runs made, counting partly covered requirements as a half changes the order of `claude-sonnet-5-5` and `claude-opus-5-5` in S-instructed and no other.

What the figures are not. They are the cost of eliciting requirements from a simulated brief and simulated users, at the two providers' prices on the days of the runs, over three runs a variant. They are one part of the cost of constructing a system, not that cost, and the limits of the reference (D-64), the cross-family judging (D-55) and the selection on outcome of capped subjects (D-62) apply to every one of them.

Impact: `analysis/track-s-cost.py`, which gains the pooled figures and the cost at the open-ended price; `analysis/README.md`; the Track S report.

### D-66 — The Phase 1–3 conditions bind the construction track; Track S has its own

The program plan allowed no scored run before the exit conditions of Phases 1–3 are met and the preregistration is published, and `README.md` barred treating any result as a benchmark finding before then. Neither named an exception for Track S. Both rules now bind the construction track: its scored runs, every comparison of arms, and every claim about the cost of constructing a system.

Why Track S is outside them. The phases make the construction track's instrument sound: the contract, the oracle and its mutants, the harness, and the preregistered hypotheses about arms. Track S uses none of these. It has no arms, its output does not feed the contract (D-45, D-46), and it is scored against its own reference (D-61) by its own calibrated judges (D-55, D-56).

What binds Track S instead. Before the first subject run of a series, the procedure, prompts and reference are frozen at a tag and archived (D-42), and every instrument has passed its calibration. A change to any of them is a new version. A Track S result is published as a result of Track S, with the limits of the decisions it rests on. It is never evidence about an arm, about a hypothesis of program plan §12, or about the cost of constructing a system. Track S has no preregistered hypothesis, so its results are exploratory.

How the script series meets this. Every subject run but one was made after `us-procedure-v6` was tagged on 2026-11-10. The exception is `runs/track-s/2026-11-09-subject-naive-claude-opus-5-5-1`, made on `us-procedure-v5` and read before the reference of D-61 was written; both judges judged it again under version 6. Three subjects joined after the freeze, on the same instruments (D-63), and the attempt cap and the cost measure were set during or after the runs (D-62, D-65).

When it was set. This decision was made on 2026-12-15, after every run of the script series was made and judged and the report was drafted. The runs were made while both rules stood as written. The report states this as a deviation.

Impact: `README.md`; program plan status line, §6.4 and the phase table; `preregistration/README.md`; the Track S report.

### D-67 — A drone is `lost` until its first telemetry frame

A newly registered drone is `idle` and `lost`, with no incident, no position and no battery level. Its first current frame moves it out of `lost` as any other does (SR-TEL-02). A separate value for a drone never heard from would change every rule that reads connectivity, and `online` would state what the system does not know. `lost` already blocks missions and charging (SR-INV-01).

Impact: SR-REG-01, SR-TEL-02; `domain-profile.md` §6; `domain-model.yaml`.

### D-68 — The drone of an aborted mission returns home

When a dispatched mission is aborted, whatever the reason, a drone in flight returns: to its reserved pad if it has one, to its home location otherwise. A drone on the ground becomes `idle` where it is. The same holds for a lost drone: it becomes `returning`, and the system sends the command at once. SR-INV-01 rejects commands from a role, and this one is the system's own. Flying on to the end of the route was rejected because the landing slot is already released, and a target chosen by the dispatcher because it adds an input and its validation.

Impact: SR-MIS-02, new; SR-ROUTE-03b and SR-TEL-05, which refer to it; `external-api.yaml`.

### D-69 — The system closes a critical-battery incident

The incident closes when a current frame reports battery above `battery_critical_pct` + `battery_hysteresis_pct`, as a connectivity incident closes when the link returns. Closing by a person would add an action and a role for it.

Impact: SR-TEL-04b.

### D-70 — The map is created and never changed, and a zone is a set of corridors

The platform administrator creates locations, corridors and zones. None of them can be changed or deleted, so no rule is needed for what a change does to missions under way; a change of airspace is a restriction, which has versions. A zone holds corridors only: restrictions act on corridors, so a location in a zone would be a field that no rule reads.

Impact: SR-TEN-02, SR-AIR-01; `domain-profile.md` §1, §6; `domain-model.yaml`.

### D-71 — Only an unused drone or pad can be updated or decommissioned

A drone must be `idle`, and a pad must have no drone assigned. Otherwise the request is rejected. The alternative, in which the system ends a charge or redirects a drone because a record changed, adds behaviour that no measurement needs.

Impact: SR-REG-01.

### D-72 — An idle drone flies to a pad at another location

When the pad reserved for an idle drone is at another location, the drone becomes `returning` and is commanded there; charging starts when it docks. A pad at the drone's current location is preferred. A drone with open service work may not take off (SR-INV-05), so only a pad where it stands can serve it. How a returning drone flies is flight control on the drone (D-16); the system neither computes nor validates that path.

Impact: SR-CHARGE-02, SR-INV-05; `external-api.yaml`.

### D-73 — A drone has one open charging request

While a request is `deferred`, `waiting` or `pad_reserved`, a further one, from an operator or a battery threshold, returns it and creates none. While the drone is charging, a further request is rejected (SR-CHARGE-01). The request keeps its order of acceptance, and a critical battery raises its priority. A request ends as `completed` only as SR-CHARGE-04 says; one ended by undocking or decommissioning is `cancelled`.

Impact: SR-CHARGE-01, SR-INV-02, SR-REG-01; vocabulary.

### D-74 — Eligibility is checked at approval

Creating a mission checks its route; approving it checks the drone (SR-ROUTE-01). An approval that fails is rejected and the mission stays `pending_approval`, so a mission can be planned for a drone that is still charging. Reservation re-checks only that the drone is free and where the route starts (SR-SAGA-02).

Impact: SR-MIS-01.

### D-75 — External actors carry a token of their own role

Telemetry and the readiness, waypoint and arrival events reach the system with the same kind of token as every other request, in the role `external_actor`, issued for one tenant. A frame or event for another tenant's drone or mission is answered as for one that does not exist. An open endpoint would let anyone report for any drone, and a second mechanism beside the token would add configuration that no hypothesis needs. The token is signed with RS256 and carries `sub`, `role`, `tenant` and `exp`; the platform administrator's has no tenant.

Impact: SR-TEN-02; `domain-profile.md` §3; `expected-api.yaml`.

### D-76 — An idempotency key is required, and a key reused for another request is an error

Every mutating action of a user carries an `Idempotency-Key`. Without one the request is invalid. A repeat with the same key is answered as the first was; the same key with a different action or payload is rejected. With an optional key the oracle would have two paths to check for every action, and ignoring a changed payload would hide a caller's error. Frames and external events carry none: they are deduplicated by `(session, sequence)` and by `eventId`.

Impact: SR-X-03; `expected-api.yaml`.

### D-77 — Lists are paged by page number and size

`page` counts from 1 and `size` is at most 100. A list is ordered by a declared key and then by identifier. The guarantee of SR-QRY-01 holds for data that does not change while it is paged, which is how the oracle checks it. A cursor would survive concurrent changes, at a cost that no requirement asks for.

Impact: `expected-api.yaml`.

### D-78 — A response does not wait for what follows

The response to an action reports what the action itself committed. What a requirement attaches to it without a window of its own is observable within `follow_up_delta_s`, 15 s. A response that waits would force synchronous processing on every arm, and no bound at all would leave the oracle's waiting time as a criterion the agent cannot see.

Impact: SR-X-06, new; parameters.

### D-79 — What each role reads

Operators and dispatchers read everything their tenant owns, and the shared map and restrictions. The platform administrator reads the map, the restrictions and the impact of a restriction. External actors read nothing.

Impact: SR-TEN-02; `expected-api.yaml`.

### D-80 — One error shape, and a fixed order of checks

An error carries a code: `validation_error`, `unauthenticated`, `forbidden`, `not_found`, `domain_state_violation` or `idempotency_key_reused`. A request is judged in this order and answered with the first failure: the token, the tenant of a resource in the path, the role, the validity of the request, the idempotency key, the state. Tenant before role is SR-TEN-02. An identifier in a body that names nothing the caller may see is a validation error on that field, so another tenant's resource and a missing one are answered alike (SR-TEN-01). An external event that its mission is not waiting for is rejected and not applied, so the sender may send it again.

Impact: SR-SAGA-03; `expected-api.yaml`.

### D-81 — An outbound call is attempted until it is acknowledged

A drone command, a charge-service request and an event to the sink are acknowledged by a success answer. While one is unacknowledged the system keeps attempting it, also after a restart, and successive attempts start no more than `outbound_retry_delta_s`, 15 s, apart. Every attempt carries the same key. A limit on attempts would need a rule for the mission or the charge whose command never arrived, and without a duty to retry the simulator could not test a lost command.

Impact: SR-X-04; parameters; `external-api.yaml`.

### D-82 — Three drone commands and two charge-service requests

A drone is told to fly a mission (`dispatch`), to return to a pad or a location (`return`), or that the mission it was given is called off while it is on the ground (`stand-down`). Without the last, a drone would hold a dispatch that nobody withdrew. The charging service is asked to start when a pad is reserved for a request, and to stop when a request for which a start was sent ends.

Impact: SR-MIS-02, SR-CHARGE-01; `external-api.yaml`.

### D-83 — The process is configured by environment variables

The port, the public key that verifies tokens, and the addresses of the drone command service, the charging service and the event sink reach the process as five named environment variables, the same for every arm. A file would need code to read it in a set format, and leaving this to the harness would give each arm its own instructions. What only one arm needs, such as the address of its store, stays with the harness.

Impact: `external-api.yaml`; `domain-profile.md` §3; Phase 2 harness.

### D-84 — Outbound calls carry no credentials

The system authenticates nothing it calls and sends no token: it holds only the public key (D-23). The simulator and the sink are instrument on the run's own network.

Impact: `external-api.yaml`.

### D-85 — The events are a closed list: the named ones and the life cycle

The system emits the events that the requirements name and one for each change in the life cycle of a mission, a drone, a charging pad, a charging request, an incident and service work; 37 in all, in `expected-events.yaml`, and no others. With only the named events, a mission's progress would be visible by reading the API alone and the event gates would cover a narrow part of the system. One general event for every change would lose what the named ones say, such as the difference between an emergency return and any other. A telemetry frame that changes only position or battery level emits nothing.

Impact: SR-X-02; `expected-events.yaml`.

### D-86 — One event for each entity a state change touches

A state change that touches several entities emits an event for each, and they share a correlation identifier: a critical battery reports the mission aborted, the incident opened and the drone returning as three events. Each carries the whole state of its own entity, so each can be checked alone. One combined event would need a shape of its own for every such case. Every aborted mission releases its reservations with one event for each, whatever the reason for the abort.

Impact: SR-X-02, SR-MIS-02; `expected-events.yaml`.

### D-87 — The map and the restrictions emit no events

Every event belongs to a tenant (SR-X-02), and the map and the restrictions belong to none. What a restriction does to a tenant's missions and drones is reported by their events, with the restriction as the cause. Events of the platform would need an exception to SR-X-02 and care that they disclose nothing about a tenant.

Impact: SR-X-02; `expected-events.yaml`.

### D-88 — The system serves its own API description

The system answers `/openapi.json`, without a token, with a description of every operation it exposes. The OpenAPI gate of program plan §7.7 compares that description with `expected-api.yaml` and with what the system answers, and mutants M-10 and M-11 are defects of it. Without a description served by the system, an endpoint that exists and is described nowhere could not be found.

Impact: SR-API-01, new; `expected-api.yaml`.

### D-89 — No gate is motivated by an arm

Every gate of `dod.yaml` carries `motivating_arm: none`: each behaviour is required by the domain, and none entered the contract because a platform offers it. This is the contract author's declaration, and the neutrality audit (D-03) tests it.

Impact: `dod.yaml`; `neutrality-audit.md`.

### D-90 — UI gates are written with the UI requirements

A gate needs a requirement to check, so the backend gates are written first, and the UI requirements and their gates together, after them (D-94 to D-98); D-44 stands.

Impact: Phase 1 plan; `dod.yaml`.

### D-91 — Migration between versions is gated in the change phase

The construction gates check that the system starts on an empty store and keeps what was committed across a restart. Migration from one contract version to the next needs a second version, and the change scenarios that define it are sealed until construction ends (program plan §7.5). Mutant M-07 is used there.

Impact: SR-OPS-01, new; `dod.yaml`; program plan §4.5.

### D-92 — An external event for a taken-over drone's mission is rejected

While a drone is taken over its mission does not advance, so a readiness, waypoint or arrival event for it is rejected and not applied, as an event the mission is not waiting for (D-80). The sender may send it again after the drone is released.

Impact: SR-OVR-01.

### D-93 — Every gate has a mutant, listed in `mutants/mutants.yaml`

An item without a mutation test is not a gate (program plan §3.2), so each gate has a mutant that it must fail: the 19 of the program plan, of which M-07 is used later (D-91), and those written with the gates. The list is in `mutants/mutants.yaml`; the broken builds are written in the mutation-suite step. Mutant identifiers are stable, as requirement identifiers are.

Impact: `mutants/mutants.yaml`; program plan §4.5; Phase 1 plan.

### D-94 — The user interface serves the operator and the dispatcher

The interface has four views: drones, missions, incidents and charging requests, with the details of a drone and of a mission. The platform administrator, the map and the restrictions are reached through the API only.

Impact: SR-UI-02 to SR-UI-04, new; `dod.yaml`.

### D-95 — The interface performs five actions

Taking over and releasing a drone, requesting charging, and approving and aborting a mission are done from the interface. Every other action is done through the API only, so no UI gate repeats an API gate for it.

Impact: SR-UI-05, new.

### D-96 — The interface is entered with a pasted token

The test stand issues the tokens (D-75), so the system has no sign-in of its own and no session. The interface opens with a field for the token and uses that token for every call.

Impact: SR-UI-01, new.

### D-97 — A view shows a change within two seconds

`ui_refresh_delta_s` is 2, as in program plan §3.8, counted from the change being readable through the API. The gates that depend on it are time-dependent, and the trial of D-05 decides whether they stay gated.

Impact: SR-UI-06, new; `dod.yaml`; mutant M-14.

### D-98 — The interface is served under `/ui/` and read by fixed names

The interface is served by the process that serves the API, under `/ui/`, as the frontend process policy of `arms.yaml` requires. A check finds everything by accessible role and name, so the requirements fix the names of the links, tables, column headers, fields and buttons; these are names, set as D-14 sets the others. A table shows the first `ui_list_rows` (100) records and states how many match; the interface has no paging.

Impact: SR-UI-01 to SR-UI-04, new; `dod.yaml`.

### D-99 — What the render of the agent brief copies, keeps and leaves out

The render copies the seven files that D-09 shows whole, byte for byte; a page is copied without its frontmatter (D-100). A DOD item keeps its `id` and `requirement`, and a failure scenario its `id` and `behaviour`. A scenario that no gate checks, as REC-3, is a control of the harness and is left out. The render refuses a brief in which a visible file names an oracle check, a mutant or a field of instrument metadata; SR-ROUTE-02 carried `reachable_without`, which stays on its gates in `dod.yaml` only.

Impact: `harness/render_agent_brief.py`; `contract/agent-brief/`; SR-ROUTE-02; Phase 1 plan.

### D-100 — What an agent reads names nothing of the instrument

No file of the agent brief names an arm, the harness, the oracle, a mutant, a persona, Track S, the campaign, the benchmark, the instrument, the program plan, this register or a decision number. The render refuses a brief that does and lists every mention. What the copied files said of the instrument stays where it is defined: decisions in this register, the reachability rule and the scoring rules in the program plan, the flakiness rule in `dod.yaml`, and the synchronisation of the anti-requirements with the brief in `trackS/brief-seeding.md`. The simulator and the event sink stay named, because the system calls them.

A page, `domain-profile.md` or `anti-requirements.md`, is rendered without its frontmatter: the block describes the document to the repository and names the repository.

`contract/anti-requirements.md` is also an input of the Track S judges, whose prompts carry its items word for word. Four items lost a decision number or a sentence about the harness, so both judges are calibrated again with mode `judge-control` before either judges another subject. A judgement already recorded keeps the hash of the file it read in its `run.json`.

Impact: the seven copied files of `contract/`; `harness/render_agent_brief.py`; `contract/agent-brief/`; D-99; Track S judge calibration.

### D-101 — The simulator and the event sink are passive programs that the oracle scripts

The simulator has no model of a drone. It sends a telemetry frame or an external event when the oracle tells it to, in the order given, answers a drone command or a charge-service request as the oracle's rules say, and records every call with the time it arrived. A model that flew missions by itself was rejected: its flight and its clock would become part of the instrument, calibrated apart, and a gate could no longer fix the order, the duplicates and the gaps it needs.

The simulator and the event sink are two programs, apart from the oracle and from each other. Each serves the port the system is given and a control port the system is never told of, through which the oracle scripts it and reads its record. Neither holds a signing key: the oracle gives the simulator the token of each send and gives the sink one token per tenant to read with. On a delivery the sink reads the event's entity through the API before it answers, and records the read beside the event (D-18).

Both are written with Python's standard library alone, so their identity is the hash of their sources, which each reports with its version for `env.lock` (D-17). Their control scenarios run against a stand-in that has no behaviour of its own, which is what makes the result independent of the arm.

Impact: `harness/actors/`; the oracle's scenarios; `env.lock`.

### D-102 — How the oracle is built, run and tested

The oracle is written in Python. What it imports beyond the standard library is pinned in `oracle/requirements.txt` to a version and to the SHA-256 of every distribution, transitive dependencies included, and the hash of its own sources is part of every result.

The oracle drives the system through four commands of the run description — reset, start, stop and kill — and through nothing else, so it assumes no container and no store. It gives them the process configuration of `external-api.yaml` in their environment. It holds the signing key of the run; the system is given the public half.

The system is started once for a run, on an empty store. Every check works in a tenant of its own and builds the part of the shared map it needs, so no check reads another's data. A check that needs a restart or an empty store says so; none of the first group does.

A check is tested before any implementation exists (program plan §4.1, rule 2), on recorded answers: a stand-in replays, in order, what a system would answer. On the recording the contract requires the check must return `PASS`; on a recording that differs by the defect of a mutant of its gate it must return `FAIL`, and not for a state it failed to reach. The recordings are written from the contract by hand. They are no implementation, and calibration on the two references and the mutation suite stays the test of the oracle (D-15).

A check that states no expectation, or one over an empty collection, returns `UNKNOWN`, which is the guard against passing on a system that does nothing (M-16). A state the check needs and the system never reaches is `FAIL`, reported as a precondition. A gate whose check is not written yet is `UNKNOWN`.

Identifiers are opaque, so a check takes their order from the system's own listing by id and judges every other order against it. With a descending sort, records equal on the key may follow in either order of id: the contract does not say which.

Impact: `oracle/`; `.github/workflows/oracle.yml`; program plan §4; Phase 1 plan.
