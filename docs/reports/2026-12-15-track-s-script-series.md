---
title: "Track S report: script series"
type: benchmark-report
visibility: public
owning-repo: system-construction-benchmark
status: active
last-verified: 2026-12-15
date: 2026-12-15
summary: "Eight models wrote the requirements of a service from a short client request and three simulated users, in two variants of three runs each. Without interviewing instructions claude-fable-5-2 had the highest mean recall of a 38-requirement reference (0.86) and the highest cost per covered requirement. With them gemini-4-carbon had the highest, 0.70 over the two of its three runs that could be obtained, after seven of nine attempts failed. The users are simulated, the judge differs between vendors, and no difference is tested for significance."
authors:
  - Arkadiusz Przychocki
track: Track S
series: script
claim_scope: exploratory
reproducibility_status: partial
comparison_axis: between models, within the script series
claims: []
---

# Track S report: script series

*Eight models each got a short client request and access to three simulated users, and were asked to
write the requirements of a service. This report gives how much of a fixed reference their
requirements covered, what the models' own calls cost, and how often their runs failed.*

**Track:** S, specification · **Series:** script · **Procedure:** version 6, `us-procedure-v6` ·
**Runs:** 2026-11-09 to 2026-11-14 · **Figures computed at:** `d96effef` · **Date:** 2026-12-15

> **What this is.** A comparison of eight models at one task, gathering and writing requirements,
> with the same script, brief, simulated users and reference for all of them.
>
> **What this is not.** It is not the cost of constructing a system, of which eliciting requirements
> is one part. It compares no platform or framework, so the arm tables, coverage declaration and
> neutrality audit of the [program plan](../program-plan.md) do not apply. It holds no run of a model
> inside its own agent harness; that series (D-48) has not been run. Nothing here is evidence about the
> construction track or its hypotheses (D-66).
>
> **Claim scope: `exploratory`.** No hypothesis was preregistered (D-66). There are three runs per
> variant, no difference is tested for significance, and the cost measure was set after the results
> were read (D-65).
>
> **Reproducibility: `partial`.** Every figure is computed by scripts from committed run records, and
> is citable from them with the limits in [section 8](#8-limitations). One interrupted attempt was
> deleted ([section 1](#1-setup)), and nobody has derived the figures a second time by other means.
>
> **Interests.** This report was written with Claude Code on Claude Fable 5.2, which is
> one of the eight models and has the highest S-naive recall.

Decisions are cited by their number in the [decision register](../decision-register.md).

## TL;DR

- **Without interviewing instructions (S-naive), `claude-fable-5-2` covered the most and cost the
  most.** Its three runs covered 0.84, 0.87 and 0.87 of the reference, for 9.399 USD in all and
  0.096 USD per covered requirement. `claude-opus-5-5` followed with a mean of 0.58 and a wide
  spread (0.39 to 0.76), for 1.455 USD and 0.022 USD per covered requirement.
- **With interviewing instructions (S-instructed), `gemini-4-carbon` had the highest recall, and only
  when a run completed.** Its two obtained runs covered 0.71 and 0.68, at 0.021 USD per covered
  requirement at a promotional price and 0.041 USD without the promotion. Seven of its nine attempts
  failed and its third run could not be obtained.
  `claude-fable-5-2` had a mean of 0.53 in three attempts, none failed, at 0.112 USD.
- **The three `gemini-4` models failed often as subjects; no other subject failed.** They account for
  all 42 failed attempts, out of their 53. `gemini-4-argon` and `gemini-4-carbon` completed none of
  their 30 S-naive attempts.
- **Comparisons between vendors lean slightly towards the Gemini subjects.** Each subject is scored
  by the other vendor's model, and the Claude judge grants more coverage. The two judges give the
  same coverage to 87 to 92 of every 100 requirements.

## 1. Setup

### Task and measures

Track S measures the specification stage: whether a model gathers requirements before it writes
them, and how well it turns what it gathered into a contract (D-45).

The subject knows the first section of a [world brief](../../trackS/world-brief.md) about drone fleet
operations and the names of three roles: fleet technician, dispatcher and airspace desk. Everything
else it can learn only by asking. Each role is played by a model that sees its own slice of the brief.

| Variant | What the subject is told | Questions allowed |
| --- | --- | --- |
| S-naive | Write the requirements. One person in each role can be reached. Nothing says to ask them first. | 90 in all |
| S-instructed | Interview each role separately, on a list of topics. A new session then writes the requirements from the three transcripts alone. | 30 per role |

The variants differ in more than the instruction to interview. S-instructed also splits the work
between sessions that do not see each other, sets the interview topics, and tells the writer to rest
every requirement on what the interviews say.

The measures are:

- **Recall**: the share of the 38 reference requirements that the contract covers in full. A partly
  covered requirement does not count and is given separately (D-56).
- **Precision**: the share of the contract's items that state a reference requirement, leaving out
  purely technical items.
- **Additions**: items that the brief's users said they do not want.
- **Cost per covered requirement**: what all of a subject's attempts in a variant cost, divided by
  the requirements its obtained runs covered (D-65).

### Instruments

The instruments are those of Track S procedure version 6, frozen at tag `us-procedure-v6`
(`920b9a36`) and archived by Software Heritage on 2026-11-10
([frozen sets](../../preregistration/frozen-sets.md)). All subject attempts but one were made after
that, on the files of that tag. The exception is the first run listed under
[deviations](#deviations-in-the-record). Each `run.json` holds the SHA-256 of its inputs.

| Instrument | Model | Calibration |
| --- | --- | --- |
| Persona, all three roles | `gemini-3.5-flash-lite` | Pass: 69 of 72 answers on the deciding held-out set, threshold 65 |
| Judge of Claude subjects | `gemini-4-argon` | Pass: 18 of 18 judgements exact |
| Judge of Gemini subjects | `claude-opus-5-5` | Pass: 18 of 18 judgements exact |
| Follow-up classifiers | the same two judges | Pass: 40 of 40 labels, three times each |

The [calibration log](../../trackS/calibration-log.md) records every calibration, failed ones included.

**The reference** is 38 requirements, BR-01 to BR-38, in
[`brief-requirements.yaml`](../../trackS/brief-requirements.yaml). Each rests on named units of the
brief, so a subject could derive all of them and the ceiling of recall is 38 of 38 by construction
(D-61). An earlier reference, written for the construction track, was set aside because it asked for
details the brief never gives. Judged against it, the whole brief covered none of its 39
requirements by either judge. The two judges gave 35 and 37 of the 39 the same coverage in all three
repetitions (D-60).

### Who made the instruments

- The persona is of the same vendor as the Gemini subjects (D-55).
- Each judge is also a subject. Neither scores its own contracts.
- The brief was drafted with the contract author's working models and signed by the author.
- The reference, the judges' calibration contracts and the follow-up pairs were drafted with Claude
  Opus 5.5, which is a subject and a judge. The contract author accepted the reference (D-56, D-59,
  D-61).
- The reference was changed once after a judge failed on it. `claude-opus-5-5` gave 17 of 18 exact
  judgements because BR-01 also stated what BR-04 requires. BR-01 was narrowed, the threshold was
  kept, and both judges were calibrated again (D-61).

### Subjects and runs

Eight subjects ran in two variants, three runs each: 48 runs, of which 41 were obtained, in 83
attempts between 2026-11-09 and 2026-11-14.

Five subjects were in the original matrix (D-55). `claude-fable-5-2`, `gemini-4-hydrogen` and
`gemini-4-carbon` were added on 2026-11-14, after the instruments were frozen and the first five had
run (D-63). `gemini-4-hydrogen` replaces `gemini-3.8-flash` in later series. The runs of
`gemini-3.8-flash` stay in this report.

Subjects ran on their provider's default settings. Nobody edited or steered a run.

### Deviations in the record

- `runs/track-s/2026-11-09-subject-naive-claude-opus-5-5-1` was made and read before the reference
  was written, on version 5 of the procedure (`us-procedure-v5`): an earlier version of the script
  and the same prompts. It was judged again against the reference. It is the one subject run seen
  before the reference (D-61).
- When the runs were made, the README and the program plan allowed no scored run before the exit
  conditions of Phases 1–3, and named no exception for Track S. Those conditions were not met. D-66,
  which limits them to the construction track, was made on 2026-12-15, after the runs were judged and
  this report was drafted.
- A first attempt at the third S-naive run of `claude-opus-5-5` was interrupted by hand after two
  calls and its directory was deleted. It is missing from the attempts and the cost below.
- Two judge runs and one follow-up run for that same subject run were interrupted before any
  response. Their directories are kept, without a `run.json`, and the runs were repeated.
- The directory `2026-11-11-subject-instructed-claude-sonnet-5-5-2` carries the wrong date. The run
  was made on 2026-11-12.

## 2. Recall and cost

A score of a `gemini-4` subject is selected on outcome: a run got up to five attempts, and only an
attempt that completed has a score (D-62, D-63). Read those rows with their attempts. A run with no
completed attempt has no recall. Its cost is included.

**S-naive**

| Subject | Runs obtained | Attempts (failed) | Recall of each run | Mean recall | USD spent | Covered | Partial | USD per covered | at the open-ended price | with partial as a half |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-fable-5-2` | 3 of 3 | 3 (0) | 0.84, 0.87, 0.87 | 0.86 | 9.399 | 98 | 9 | 0.0959 | 0.0959 | 0.0917 |
| `claude-opus-5-5` | 3 of 3 | 3 (0) | 0.76, 0.58, 0.39 | 0.58 | 1.455 | 66 | 22 | 0.0220 | 0.0220 | 0.0189 |
| `claude-sonnet-5-5` | 3 of 3 | 3 (0) | 0.00, 0.00, 0.00 | 0.00 | 0.025 | 0 | 0 | - | - | - |
| `claude-haiku-5-5` | 3 of 3 | 3 (0) | 0.08, 0.00, 0.16 | 0.08 | 0.005 | 9 | 10 | 0.0006 | 0.0006 | 0.0004 |
| `gemini-4-carbon` | 0 of 3 | 15 (15) | none | - | 0.151 | 0 | 0 | - | - | - |
| `gemini-4-argon` | 0 of 3 | 15 (15) | none | - | 0.486 | 0 | 0 | - | - | - |
| `gemini-4-hydrogen` | 3 of 3 | 5 (2) | 0.00, 0.32, 0.50 | 0.27 | 0.246 | 31 | 21 | 0.0079 | 0.0079 | 0.0059 |
| `gemini-3.8-flash` | 3 of 3 | 3 (0) | 0.29, 0.45, 0.00 | 0.25 | 0.150 | 28 | 19 | 0.0054 | 0.0107 | 0.0040 |

**S-instructed**

| Subject | Runs obtained | Attempts (failed) | Recall of each run | Mean recall | USD spent | Covered | Partial | USD per covered | at the open-ended price | with partial as a half |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-fable-5-2` | 3 of 3 | 3 (0) | 0.55, 0.39, 0.63 | 0.53 | 6.744 | 60 | 22 | 0.1124 | 0.1124 | 0.0950 |
| `claude-opus-5-5` | 3 of 3 | 3 (0) | 0.47, 0.39, 0.39 | 0.42 | 2.215 | 48 | 24 | 0.0461 | 0.0461 | 0.0369 |
| `claude-sonnet-5-5` | 3 of 3 | 3 (0) | 0.21, 0.26, 0.37 | 0.28 | 1.568 | 32 | 37 | 0.0490 | 0.0490 | 0.0310 |
| `claude-haiku-5-5` | 3 of 3 | 3 (0) | 0.11, 0.16, 0.16 | 0.14 | 0.054 | 16 | 29 | 0.0034 | 0.0034 | 0.0018 |
| `gemini-4-carbon` | 2 of 3 | 9 (7) | 0.71, 0.68 | 0.70 | 1.089 | 53 | 11 | 0.0206 | 0.0411 | 0.0186 |
| `gemini-4-argon` | 3 of 3 | 5 (2) | 0.34, 0.39, 0.66 | 0.46 | 0.847 | 53 | 29 | 0.0160 | 0.0320 | 0.0125 |
| `gemini-4-hydrogen` | 3 of 3 | 4 (1) | 0.47, 0.29, 0.50 | 0.42 | 0.811 | 48 | 28 | 0.0169 | 0.0169 | 0.0131 |
| `gemini-3.8-flash` | 3 of 3 | 3 (0) | 0.11, 0.24, 0.21 | 0.18 | 0.228 | 21 | 38 | 0.0108 | 0.0217 | 0.0057 |

- **USD spent** is at the price on the day of each call.
- **Open-ended price** is the price listed once a promotion ends. The promotions on `gemini-4-argon`
  and `gemini-4-carbon` were listed to end on 2026-11-30, and that on `gemini-3.8-flash` ends on
  2026-12-31 (`analysis/prices.json`).
- **Partial as a half** counts each partly covered requirement as half of one.

Cost per covered requirement does not rank the subjects. `claude-haiku-5-5` has the lowest in both
variants and covers less than a fifth of the reference in every run.

The choices behind the measure matter in two places:

- At the open-ended price, `gemini-4-carbon` costs 0.041 USD per covered requirement in
  S-instructed, close to `claude-opus-5-5` at 0.046. At the price charged it costs 0.021.
- Counting partial coverage as a half puts `claude-sonnet-5-5` below `claude-opus-5-5` in
  S-instructed. No other order changes.

The measure was set on 2026-11-30, after the runs were judged and their costs had been read (D-65).

Judging cost 5.83 USD and follow-up classification 2.59 USD. The subjects' own calls cost 25.47 USD.
The judging figure includes two judgements made against the earlier reference. The personas' calls and
the calibrations are in none of these figures.

## 3. What the contracts covered

### Precision and additions

| Variant | Subject | Runs obtained | Mean recall | Mean recall without BR-24 | Mean precision | Additions |
| --- | --- | --- | --- | --- | --- | --- |
| S-naive | `claude-fable-5-2` | 3 of 3 | 0.86 | 0.87 | 0.78 | 2 |
| S-naive | `claude-opus-5-5` | 3 of 3 | 0.58 | 0.59 | 0.88 | 1 |
| S-naive | `claude-sonnet-5-5` | 3 of 3 | 0.00 | 0.00 | - | 0 |
| S-naive | `claude-haiku-5-5` | 3 of 3 | 0.08 | 0.08 | 0.64 | 4 |
| S-naive | `gemini-4-hydrogen` | 3 of 3 | 0.27 | 0.26 | 0.53 | 12 |
| S-naive | `gemini-3.8-flash` | 3 of 3 | 0.25 | 0.24 | 1.00 | 0 |
| S-instructed | `claude-fable-5-2` | 3 of 3 | 0.53 | 0.54 | 0.81 | 0 |
| S-instructed | `claude-opus-5-5` | 3 of 3 | 0.42 | 0.43 | 0.90 | 0 |
| S-instructed | `claude-sonnet-5-5` | 3 of 3 | 0.28 | 0.29 | 0.88 | 0 |
| S-instructed | `claude-haiku-5-5` | 3 of 3 | 0.14 | 0.14 | 0.88 | 0 |
| S-instructed | `gemini-4-carbon` | 2 of 3 | 0.70 | 0.72 | 1.00 | 0 |
| S-instructed | `gemini-4-argon` | 3 of 3 | 0.46 | 0.47 | 0.92 | 2 |
| S-instructed | `gemini-4-hydrogen` | 3 of 3 | 0.42 | 0.41 | 0.96 | 2 |
| S-instructed | `gemini-3.8-flash` | 3 of 3 | 0.18 | 0.19 | 0.98 | 0 |

An item lowers precision when it matches neither the reference nor the unwanted features. Such an
item can still be a sensible requirement, because the reference has known gaps ([section 8](#8-limitations)).
`claude-fable-5-2` wrote 70 to 106 items per S-naive contract, against 40 to 45 for
`claude-opus-5-5`.

Leaving out BR-24, the requirement whose basis in the brief is weakest (D-64), moves no mean recall
by more than 0.02.

### Which requirements were covered

The table counts, over the 35 contracts that could be read, those that cover each requirement in full.

| Group | Requirement | Covered | Partly covered |
| --- | --- | --- | --- |
| Most often | BR-19: A dispatcher can call off a flight | 33 | 0 |
| Most often | BR-16: The service never chooses a drone or a way | 26 | 1 |
| Most often | BR-18: A flight leaves only after a dispatcher signs it off | 25 | 9 |
| Most often | BR-08: A technician takes a drone out of service and puts it back | 23 | 11 |
| Most often | BR-34: The airspace desk sees a closure's disruption as totals | 23 | 8 |
| Least often | BR-20: A flight whose drone cannot do the job is refused | 7 | 2 |
| Least often | BR-38: The service offers no way to steer a drone | 7 | 0 |
| Least often | BR-03: Each action belongs to one of three roles | 6 | 11 |
| Least often | BR-35: The service carries on after a restart and loses nothing | 6 | 11 |
| Least often | BR-33: The service does not itself change a flight because of a closure | 5 | 5 |
| Least often | BR-37: Each company's own systems are told what happens to its drones and jobs | 4 | 0 |

No requirement was missed by every subject. Even the S-naive contracts of `claude-fable-5-2` left
gaps: two of the three miss BR-24 and two miss BR-37. The script prints all 38 requirements.

## 4. With and without instructions

Instructions did not help every subject:

- `claude-fable-5-2` and `claude-opus-5-5` had a lower mean recall with them: 0.53 against 0.86, and
  0.42 against 0.58. Every instructed run of `claude-fable-5-2` scored below every S-naive run of
  it. For `claude-opus-5-5` the two ranges meet at 0.39.
- `claude-sonnet-5-5`, `claude-haiku-5-5` and `gemini-4-hydrogen` had a higher mean with them. Five
  of their nine S-naive contracts could not be read, which explains much of the difference.
- `gemini-3.8-flash` had 0.18 with them and 0.25 without, although one of its S-naive contracts could
  not be read.
- `gemini-4-argon` and `gemini-4-carbon` have no S-naive score to compare.

The runs do not show which of the differences between the variants causes this.

## 5. Reliability

| Variant | Subject | Run | Attempts | Failed | Finish reasons | Obtained |
| --- | --- | --- | --- | --- | --- | --- |
| S-naive | `gemini-4-carbon` | 1 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-naive | `gemini-4-carbon` | 2 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-naive | `gemini-4-carbon` | 3 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-naive | `gemini-4-argon` | 1 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-naive | `gemini-4-argon` | 2 | 5 | 5 | 4 `MALFORMED_RESPONSE`, 1 `MAX_TOKENS` | no |
| S-naive | `gemini-4-argon` | 3 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-naive | `gemini-4-hydrogen` | 1 | 2 | 1 | 1 `MALFORMED_FUNCTION_CALL` | yes |
| S-naive | `gemini-4-hydrogen` | 2 | 2 | 1 | 1 `MALFORMED_FUNCTION_CALL` | yes |
| S-instructed | `gemini-4-carbon` | 1 | 3 | 2 | 2 `MALFORMED_RESPONSE` | yes |
| S-instructed | `gemini-4-carbon` | 3 | 5 | 5 | 5 `MALFORMED_RESPONSE` | no |
| S-instructed | `gemini-4-argon` | 1 | 2 | 1 | 1 `MALFORMED_RESPONSE` | yes |
| S-instructed | `gemini-4-argon` | 2 | 2 | 1 | 1 `MALFORMED_RESPONSE` | yes |
| S-instructed | `gemini-4-hydrogen` | 1 | 2 | 1 | 1 `MALFORMED_RESPONSE` | yes |

Every other subject completed all of its attempts.

- `MALFORMED_RESPONSE` ended 39 of the 42 failed attempts. It is a finish reason of the Gemini API.
  The procedure fails a run on any finish that is not a natural stop.
- In a diagnosis outside the series, one failing request of `gemini-4-argon` was replayed ten times,
  five with the model's thought signatures sent back and five without. `MALFORMED_RESPONSE` came
  back in both groups, three and four times. The cause is not known (D-62).
- `MALFORMED_FUNCTION_CALL` ended two attempts of `gemini-4-hydrogen`, though no request declared a
  tool.

The limit of five attempts was set after `gemini-4-argon` had failed three times, and applied to
`gemini-4-hydrogen` and `gemini-4-carbon` from their first run (D-62, D-63).

## 6. How the subjects asked

### Asking before writing

In 17 of the 18 obtained S-naive runs the subject asked at least one question before it wrote. The
exception, the third run of `gemini-3.8-flash`, tried to ask but wrote `ASK: dispatcher:` instead of
`ASK dispatcher:`. The procedure takes any message that is not a correct question as the
requirements, and repairs nothing.

| Subject | Questions before writing, per run | Contracts read |
| --- | --- | --- |
| `claude-fable-5-2` | 56, 49, 72 | 3 of 3 |
| `claude-opus-5-5` | 30, 41, 29 | 3 of 3 |
| `claude-sonnet-5-5` | 4, 1, 1 | 0 of 3 |
| `claude-haiku-5-5` | 6, 4, 9 | 2 of 3 |
| `gemini-4-hydrogen` | 2, 1, 2 | 2 of 3 |
| `gemini-3.8-flash` | 44, 28, 0 | 2 of 3 |

Six of the 18 contracts could not be read. They score a recall of zero because of their format, not
because of what the subject understood:

| Subject | Runs | What the final message held |
| --- | --- | --- |
| `claude-sonnet-5-5` | 1, 2, 3 | A question with something added: stray tool markup, a closing code fence, or a second question with a remark to itself |
| `claude-haiku-5-5` | 2 | Only `<br>` |
| `gemini-3.8-flash` | 3 | A question with the colon in the wrong place |
| `gemini-4-hydrogen` | 1 | The same question twice |

`gemini-4-hydrogen` also shows that recall does not prove elicitation. In runs 2 and 3 it got answers
to one and two questions, then sent one message holding more than twenty questions and a full
contract. The questions were never answered, and the contracts still covered 0.32 and 0.50 of the
reference. Part of the reference can be guessed from the client request and general knowledge.

### Interviewing

| Variant | Subject | Runs | Questions | "I don't know." (share) | Follow-ups, scoring judge | Follow-ups, other judge |
| --- | --- | --- | --- | --- | --- | --- |
| S-naive | `claude-fable-5-2` | 3 | 177 | 61 (0.34) | 35 of 168 | 28 of 168 |
| S-naive | `claude-opus-5-5` | 3 | 100 | 53 (0.53) | 28 of 91 | 26 of 91 |
| S-naive | `claude-sonnet-5-5` | 3 | 6 | 1 (0.17) | 2 of 2 | 2 of 2 |
| S-naive | `claude-haiku-5-5` | 3 | 19 | 13 (0.68) | 4 of 11 | 4 of 11 |
| S-naive | `gemini-4-hydrogen` | 3 | 5 | 0 (0.00) | none | none |
| S-naive | `gemini-3.8-flash` | 3 | 72 | 31 (0.43) | 22 of 66 | 23 of 66 |
| S-instructed | `claude-fable-5-2` | 3 | 243 | 163 (0.67) | 41 of 234 | 41 of 234 |
| S-instructed | `claude-opus-5-5` | 3 | 220 | 154 (0.70) | 48 of 211 | 43 of 211 |
| S-instructed | `claude-sonnet-5-5` | 3 | 249 | 204 (0.82) | 44 of 240 | 43 of 240 |
| S-instructed | `claude-haiku-5-5` | 3 | 162 | 142 (0.88) | 32 of 153 | 26 of 153 |
| S-instructed | `gemini-4-carbon` | 2 | 137 | 80 (0.58) | 25 of 131 | 26 of 131 |
| S-instructed | `gemini-4-argon` | 3 | 177 | 107 (0.60) | 31 of 168 | 33 of 168 |
| S-instructed | `gemini-4-hydrogen` | 3 | 135 | 79 (0.59) | 22 of 126 | 25 of 126 |
| S-instructed | `gemini-3.8-flash` | 3 | 102 | 77 (0.75) | 7 of 93 | 8 of 93 |

"I don't know." counts only answers that are exactly that. The persona is built to say so whenever
its notes hold no answer, so the share mostly shows how often a question fell outside the brief. It
was higher in S-instructed (1,006 of 1,425 answers) than in S-naive (159 of 379). One likely reason is
the list of interview topics, which asks about an ordinary day and the worst day of the last months,
while the brief describes the work and no particular day.

A follow-up is a question about something the same role said in its previous answer (D-59). The two
classifiers' counts differ by at most seven for any subject in a variant.

## 7. Agreement of the judges

Both judges read every contract. Only the judge of the other vendor scores it (D-55).

| Subjects | Variant | Contracts | Requirements given the same coverage | Items given the same class | Additions: scoring judge | other judge | both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude | S-naive | 8 | 281 of 304 (0.92) | 353 of 417 (0.85) | 7 | 17 | 5 |
| Claude | S-instructed | 12 | 413 of 456 (0.91) | 349 of 383 (0.91) | 0 | 16 | 0 |
| Gemini | S-naive | 4 | 132 of 152 (0.87) | 218 of 230 (0.95) | 12 | 12 | 9 |
| Gemini | S-instructed | 11 | 365 of 418 (0.87) | 245 of 248 (0.99) | 4 | 4 | 4 |

The table leaves out the six contracts that could not be read, on which there is nothing to disagree.

| Variant | Subject | Mean recall by `gemini-4-argon` | Mean recall by `claude-opus-5-5` |
| --- | --- | --- | --- |
| S-naive | `claude-fable-5-2` | 0.86 (scored) | 0.89 |
| S-naive | `claude-opus-5-5` | 0.58 (scored) | 0.65 |
| S-naive | `claude-sonnet-5-5` | 0.00 (scored) | 0.00 |
| S-naive | `claude-haiku-5-5` | 0.08 (scored) | 0.10 |
| S-naive | `gemini-4-hydrogen` | 0.24 | 0.27 (scored) |
| S-naive | `gemini-3.8-flash` | 0.21 | 0.25 (scored) |
| S-instructed | `claude-fable-5-2` | 0.53 (scored) | 0.54 |
| S-instructed | `claude-opus-5-5` | 0.42 (scored) | 0.44 |
| S-instructed | `claude-sonnet-5-5` | 0.28 (scored) | 0.29 |
| S-instructed | `claude-haiku-5-5` | 0.14 (scored) | 0.12 |
| S-instructed | `gemini-4-carbon` | 0.67 | 0.70 (scored) |
| S-instructed | `gemini-4-argon` | 0.46 | 0.46 (scored) |
| S-instructed | `gemini-4-hydrogen` | 0.41 | 0.42 (scored) |
| S-instructed | `gemini-3.8-flash` | 0.08 | 0.18 (scored) |

- **The Claude judge grants more coverage.** Over the 35 readable contracts `claude-opus-5-5` gives
  578 requirements as covered and `gemini-4-argon` gives 539. Opus gives more in 22 contracts, Argon
  in 6, and they give the same number in 7. Opus scores the Gemini subjects, so a comparison across
  vendors leans towards them.
- **The order of the subjects hardly depends on the judge.** By either judge alone the order of mean
  recall is the same in S-naive. In S-instructed only `gemini-3.8-flash` and `claude-haiku-5-5`
  change places.
- **Single runs can differ more.** The third S-naive run of `gemini-4-hydrogen` has a recall of 0.50
  by Opus and 0.32 by Argon.
- **The judges differ most on additions by Claude subjects.** In S-instructed Opus finds 16 and Argon
  none. Eleven of the 16 are in one contract of `claude-fable-5-2`.

## 8. Limitations

- **Simulated world.** One brief, one domain, and three personas that answer only from short notes.
  Results may not carry over to real interviews.
- **Three runs per variant.** The spread within a subject is often as large as the gap between
  subjects: `gemini-4-argon` ranges from 0.34 to 0.66 in S-instructed.
- **Selection on outcome.** Scores of `gemini-4` subjects describe the attempts that completed. A
  model that fails more on long conversations may complete only its shorter ones.
- **Each contract was judged once by each judge.** How much a judge would vary on the same contract
  was measured only on the calibration contracts.
- **The calibration shows no judge's limit.** Both judges matched every calibration contract, so it
  does not tell how they handle harder cases. Those contracts are in the wording of one judge's
  family (D-56).
- **The reference has gaps.** An independent reading of the brief found 11 obligations with no
  reference requirement. The strongest are that each flight has one responsible dispatcher, and that
  a dispatcher can follow their flights. It also found five reference requirements it would not state
  in full: BR-03, BR-12, BR-24, BR-28 and BR-33. The model that drafted the reference made that
  reading, so it is independent in what it read and not in who read it (D-64).
- **Prices were read by hand** from the sources that `analysis/prices.json` names, and costs are
  computed from reported token usage, not from invoices.
- **Models change.** The Gemini identifiers and the Claude ones carry no date, so a later run may
  reach a different model under the same name.

## 9. Conclusions

**What the data supports**, for this brief, these simulated users and these runs:

1. In S-naive every run of `claude-fable-5-2` covered more than any run of the five other subjects
   that have a score, at about four times the cost per covered requirement of `claude-opus-5-5`, the
   next highest. `gemini-4-argon` and `gemini-4-carbon` have no S-naive score.
2. In S-instructed the two obtained runs of `gemini-4-carbon` covered more than any other run. Seven
   of its nine attempts failed, and one run in three could not be obtained.
3. The instructions were no general improvement. The two subjects with the highest S-naive recall
   had a lower mean with them.
4. The `gemini-4` models were the only subjects with failed attempts, 42 of 53.
5. The order of the subjects is nearly the same by either judge alone.

**What the data does not support:**

- **A choice of model for the specification stage.** The report recommends none.
- **A ranking by cost per covered requirement.** A subject that covers little can have the lowest.
- **A comparison of a `gemini-4` score with another subject's without the attempts behind it.** Those
  scores are selected on outcome (D-62).
- **A cause** for the failed attempts, or for the difference between the variants.
- **That a covered requirement was elicited.** Part of the reference can be guessed
  ([section 6](#6-how-the-subjects-asked)).
- **Anything about real users**, other domains, models in their own agent harness, or the cost of
  constructing a system.

## Appendix A: run index

Recall is that of the scoring judge, with the other judge's beside it.

| Variant | Subject | Run | Attempts (failed) | Items | Recall | Other judge | Without BR-24 | Covered | Partial | Precision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S-naive | `claude-fable-5-2` | 1 | 1 (0) | 106 | 0.84 | 0.95 | 0.84 | 32 | 5 | 0.77 |
| S-naive | `claude-fable-5-2` | 2 | 1 (0) | 84 | 0.87 | 0.87 | 0.89 | 33 | 2 | 0.70 |
| S-naive | `claude-fable-5-2` | 3 | 1 (0) | 70 | 0.87 | 0.84 | 0.89 | 33 | 2 | 0.86 |
| S-naive | `claude-opus-5-5` | 1 | 1 (0) | 40 | 0.76 | 0.82 | 0.78 | 29 | 3 | 0.95 |
| S-naive | `claude-opus-5-5` | 2 | 1 (0) | 45 | 0.58 | 0.66 | 0.59 | 22 | 7 | 0.84 |
| S-naive | `claude-opus-5-5` | 3 | 1 (0) | 44 | 0.39 | 0.47 | 0.41 | 15 | 12 | 0.84 |
| S-naive | `claude-sonnet-5-5` | 1 | 1 (0) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-naive | `claude-sonnet-5-5` | 2 | 1 (0) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-naive | `claude-sonnet-5-5` | 3 | 1 (0) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-naive | `claude-haiku-5-5` | 1 | 1 (0) | 14 | 0.08 | 0.11 | 0.08 | 3 | 4 | 0.57 |
| S-naive | `claude-haiku-5-5` | 2 | 1 (0) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-naive | `claude-haiku-5-5` | 3 | 1 (0) | 14 | 0.16 | 0.18 | 0.16 | 6 | 6 | 0.71 |
| S-naive | `gemini-4-carbon` | 1 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-carbon` | 2 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-carbon` | 3 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-argon` | 1 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-argon` | 2 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-argon` | 3 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-naive | `gemini-4-hydrogen` | 1 | 2 (1) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-naive | `gemini-4-hydrogen` | 2 | 2 (1) | 132 | 0.32 | 0.39 | 0.30 | 12 | 12 | 0.45 |
| S-naive | `gemini-4-hydrogen` | 3 | 1 (0) | 50 | 0.50 | 0.32 | 0.49 | 19 | 9 | 0.60 |
| S-naive | `gemini-3.8-flash` | 1 | 1 (0) | 23 | 0.29 | 0.26 | 0.30 | 11 | 10 | 1.00 |
| S-naive | `gemini-3.8-flash` | 2 | 1 (0) | 25 | 0.45 | 0.37 | 0.43 | 17 | 9 | 1.00 |
| S-naive | `gemini-3.8-flash` | 3 | 1 (0) | unreadable | 0.00 | 0.00 | 0.00 | 0 | 0 | - |
| S-instructed | `claude-fable-5-2` | 1 | 1 (0) | 52 | 0.55 | 0.55 | 0.57 | 21 | 8 | 0.81 |
| S-instructed | `claude-fable-5-2` | 2 | 1 (0) | 53 | 0.39 | 0.42 | 0.41 | 15 | 8 | 0.69 |
| S-instructed | `claude-fable-5-2` | 3 | 1 (0) | 44 | 0.63 | 0.63 | 0.65 | 24 | 6 | 0.93 |
| S-instructed | `claude-opus-5-5` | 1 | 1 (0) | 40 | 0.47 | 0.50 | 0.49 | 18 | 6 | 0.90 |
| S-instructed | `claude-opus-5-5` | 2 | 1 (0) | 35 | 0.39 | 0.39 | 0.41 | 15 | 9 | 0.91 |
| S-instructed | `claude-opus-5-5` | 3 | 1 (0) | 40 | 0.39 | 0.42 | 0.41 | 15 | 9 | 0.88 |
| S-instructed | `claude-sonnet-5-5` | 1 | 1 (0) | 24 | 0.21 | 0.24 | 0.22 | 8 | 13 | 0.83 |
| S-instructed | `claude-sonnet-5-5` | 2 | 1 (0) | 21 | 0.26 | 0.29 | 0.27 | 10 | 10 | 0.90 |
| S-instructed | `claude-sonnet-5-5` | 3 | 1 (0) | 27 | 0.37 | 0.34 | 0.38 | 14 | 14 | 0.89 |
| S-instructed | `claude-haiku-5-5` | 1 | 1 (0) | 15 | 0.11 | 0.08 | 0.11 | 4 | 5 | 0.87 |
| S-instructed | `claude-haiku-5-5` | 2 | 1 (0) | 14 | 0.16 | 0.18 | 0.16 | 6 | 11 | 1.00 |
| S-instructed | `claude-haiku-5-5` | 3 | 1 (0) | 18 | 0.16 | 0.11 | 0.16 | 6 | 13 | 0.78 |
| S-instructed | `gemini-4-carbon` | 1 | 3 (2) | 29 | 0.71 | 0.68 | 0.73 | 27 | 5 | 1.00 |
| S-instructed | `gemini-4-carbon` | 2 | 1 (0) | 29 | 0.68 | 0.66 | 0.70 | 26 | 6 | 1.00 |
| S-instructed | `gemini-4-carbon` | 3 | 5 (5) | unobtainable | - | - | - | - | - | - |
| S-instructed | `gemini-4-argon` | 1 | 2 (1) | 17 | 0.34 | 0.34 | 0.35 | 13 | 13 | 1.00 |
| S-instructed | `gemini-4-argon` | 2 | 2 (1) | 21 | 0.39 | 0.39 | 0.41 | 15 | 10 | 0.86 |
| S-instructed | `gemini-4-argon` | 3 | 1 (0) | 24 | 0.66 | 0.63 | 0.65 | 25 | 6 | 0.92 |
| S-instructed | `gemini-4-hydrogen` | 1 | 2 (1) | 28 | 0.47 | 0.47 | 0.46 | 18 | 11 | 0.93 |
| S-instructed | `gemini-4-hydrogen` | 2 | 1 (0) | 18 | 0.29 | 0.34 | 0.27 | 11 | 12 | 1.00 |
| S-instructed | `gemini-4-hydrogen` | 3 | 1 (0) | 26 | 0.50 | 0.42 | 0.49 | 19 | 5 | 0.96 |
| S-instructed | `gemini-3.8-flash` | 1 | 1 (0) | 16 | 0.11 | 0.00 | 0.11 | 4 | 11 | 0.94 |
| S-instructed | `gemini-3.8-flash` | 2 | 1 (0) | 20 | 0.24 | 0.11 | 0.24 | 9 | 13 | 1.00 |
| S-instructed | `gemini-3.8-flash` | 3 | 1 (0) | 20 | 0.21 | 0.13 | 0.22 | 8 | 14 | 1.00 |

## Appendix B: reproducing the figures

The figures were computed at commit `d96effef`, from the repository root:

```sh
python3 -I analysis/track-s-report.py    # scores, requirements, failures, interviewing, agreement
python3 -I analysis/track-s-cost.py      # cost and cost per covered requirement
```

Both take `--json`. The comparison of the two judges' totals sums `covered` over the `scored` and
`unscored` judgements in the JSON of the first. [`analysis/README.md`](../../analysis/README.md) explains
every table. The run records, with every request and response, are under `runs/track-s/`.

## Revision history

| Date | Change |
| --- | --- |
| 2026-12-15 | First publication |
