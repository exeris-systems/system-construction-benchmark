# Oracle

External checks and their evidence format. The design — hard observation boundaries, checks, and the four verdict states — is in §4 of the [program plan](../docs/program-plan.md); the [Phase 1 plan](../docs/phase-1-plan.md) orders the work.

Every check observes only across a process boundary and returns `PASS`, `FAIL`, `UNKNOWN`, or `UNREACHABLE_IN_PARADIGM`; `UNKNOWN` is non-passing. Every evidence artifact includes a timestamp, contract version, and the command or scenario used.

## Running it

[`run.py`](run.py) reads a run description from standard input and prints the result as JSON; the head of the file gives the description's fields. It starts the system once, on an empty store, through the four commands the description names, and judges every gate of `contract/dod.yaml` in a tenant of its own (D-102). The simulator and the event sink of [`harness/actors/`](../harness/actors) must be running; the oracle scripts them through their control ports.

```sh
python3 -m pip install --require-hashes --only-binary :all: -r oracle/requirements.txt
python3 -I oracle/run.py < run.yaml > dod-result.json
```

The exit status is 0 when every gate is `PASS` or `UNREACHABLE_IN_PARADIGM`, 1 when any is not, and 2 when the run did not take place.

## Checks

| File | Gates | Checks |
| --- | --- | --- |
| [`checks_registration.py`](checks_registration.py) | DOD-REG-01 to DOD-REG-07 | 7 |
| [`checks_query.py`](checks_query.py) | DOD-QRY-01 to DOD-QRY-03 | 3 |
| [`checks_validation.py`](checks_validation.py) | DOD-VAL-01 to DOD-VAL-03 | 3 |

A gate without a check yet is reported `UNKNOWN`. [`test_oracle.py`](test_oracle.py) runs every check on recorded answers: one recording that the contract requires, on which the check passes, and one for each mutant of the gate, on which it fails.
