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

### What the figures do not cover

They are Track S subject runs only, at the standard (non-batch) price. A call with no usage report
is not priced. A run whose attempts all failed has a cost but no score, and a run with no scored
judgement against the brief-level reference has no recall. The prices are read by hand from the
sources `prices.json` names, so they can be wrong or out of date; the tests check the arithmetic,
not the prices.
