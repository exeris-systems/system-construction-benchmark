---
title: "Analysis"
type: reference
visibility: public
owning-repo: system-construction-benchmark
status: active
last-verified: 2026-11-30
---

# Analysis

Scripts that read committed run records and compute what the report gives. They are not instruments:
nothing here is called during a run, and nothing here changes a run record.

| File | What it computes |
| --- | --- |
| `track-s-cost.py` | The cost of each Track S subject run, from the subject's own calls; each subject's cost per covered requirement in each variant (D-65); the cost of judging, separately |
| `prices.json` | Per-model token prices with the date range each holds for, and where they were read |
| `test_track_s_cost.py` | Tests on synthetic calls and runs: date bounds, long prompts, cached and thought tokens, unpriced kinds, the pooling of a subject's runs |
| `track-s-report.py` | The other tables of the Track S report: scores, each reference requirement, failed attempts, S-naive behaviour, interviewing, and the agreement of the two judges |
| `test_track_s_report.py` | Tests on synthetic run records: which judgements are read, the recall with a requirement left out, agreement, failures, the pooling |

## Track S cost

```sh
python3 -I analysis/track-s-cost.py            # Markdown tables
python3 -I analysis/track-s-cost.py --json     # the same, as JSON
```

A subject run's cost counts only the calls whose role is `subject`: in S-naive the subject's
messages, in S-instructed the three interviews and the analyst. The persona answers every subject
alike and is left out. Each call is priced at the date in its `time` field, from the provider's own
usage report in `calls.jsonl`: for Gemini, prompt tokens at the input price and candidate plus
thought tokens at the output price; for Anthropic, input tokens at the input price and output
tokens, which include thinking, at the output price. A price the file does not hold, such as a cache
write, stops the script rather than counting as zero.

Attempts at one run (`-r2`, `-r3`, … under D-62) are grouped: the run's cost is what all its
attempts spent, failed ones included, and a run with no completed attempt is reported as
unobtainable. Recall is that of the run's scored judgement against `trackS/brief-requirements.yaml`;
judgements against the construction reference, made before D-61, are not used. Judge and follow-up
runs are summed per judge as the cost of measuring.

The second table pools the runs of each subject in each variant, as D-65 sets
(`docs/decision-register.md`). Its cost is that of every attempt at every run of the subject in the
variant. Its covered and partly covered requirements are summed over the runs that completed, and the
cost per covered requirement is the one divided by the other. A run that covers nothing, or has no
completed attempt, adds its cost and no requirement; a run with no completed attempt has no recall,
and the mean recall is over the runs obtained. Two further figures show what each choice changes: the
cost with a partly covered requirement counted as a half, and the cost at each model's open-ended
price, the last entry of its list in `prices.json`, which differs from the cost charged for the
models whose price on the day of the run was a promotional one.

The cost per covered requirement does not rank subjects by itself: a subject that spends little and
covers little has a low one. Read it with the recall beside it.

Prices change independently of the runs. `prices.json` records each price with the last date it
holds (`until`) and the source and date it was read. A new price is added as a new entry; the one
edit allowed to an existing entry is giving the open-ended one its `until`, the last day it held.

### What the cost figures do not cover

They are Track S subject runs only, at the standard (non-batch) price. A call with no usage report
is not priced. A run whose attempts all failed has a cost but no score, and a run with no scored
judgement against the brief-level reference has no recall. The prices are read by hand from the
sources `prices.json` names, so they can be wrong or out of date; the tests check the arithmetic,
not the prices.

## Track S report tables

```sh
python3 -I analysis/track-s-report.py            # Markdown tables
python3 -I analysis/track-s-report.py --json     # the same, as JSON
```

The script groups attempts by run as `track-s-cost.py` does and reads, for the attempt that
completed, its `subject.json`, its two judgements against `trackS/brief-requirements.yaml` and its
two follow-up readings. A judgement or a follow-up reading counts when its run completed; a
directory with no `run.json` is not a run. Two readings of one kind for one subject run stop the
script, since nothing in it chooses between them.

| Table | What it gives |
| --- | --- |
| Scores of each run | The scored judgement's recall, covered and partly covered requirements, precision, user-visible additions and technical items; the recall with one requirement left out; the recall and precision of the unscored judgement |
| Each subject in each variant | Runs obtained, attempts, failures by finish reason, and the means of the obtained runs |
| Each reference requirement | The obtained runs whose scored judgement gives it as covered or partly covered, per variant; the runs in which both judges give it one coverage, per family of subject |
| Failed attempts | Every failed attempt, with the call it failed at and the finish reason |
| S-naive: asking before writing | Whether the subject asked before it wrote, the turns before its first contract, and whether the contract could be read |
| Interviewing | Questions, the answers that are exactly "I don't know.", the interviews that ended at the question limit, and the follow-ups each classifier counts |
| Agreement of the two judges | Per run and per family of subject in each variant: requirements given one coverage, items given one class, and the items each judge classes as a user-visible addition |

The recall with a requirement left out is the covered requirements other than it, over the reference
less one. It leaves out BR-24 unless `--without` names another (D-64). A mean is over the obtained
runs that have the figure: an unreadable contract has a recall of zero and no precision. An answer
counts as unanswered only when it is exactly "I don't know.", the answer the procedure gives when the
persona's check keeps no sentence; an answer that says so of a part and goes on is not counted.

A contract with no item gives the judges nothing to differ on, so the agreement tables leave it out,
and the number of runs beside each agreement figure is the number of contracts both judges read.

### What the report tables do not cover

They give no cost, which is in `track-s-cost.py`, and no test of whether a difference between two
subjects is larger than the spread of three runs. They report the judgements as recorded: neither
judge is checked here, and where the two differ the tables show both without saying which is right.
