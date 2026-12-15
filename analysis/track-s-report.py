#!/usr/bin/env python3
"""The tables of the Track S report other than cost, from the committed run records.

Reads every run under runs/track-s/ and prints, per subject run and pooled:

- scores: recall, precision and additions of the scored judgement against the brief-level reference
  (trackS/brief-requirements.yaml), the recall with one requirement left out (BR-24 by default), and
  the unscored judgement of the same contract by the judge of the subject's own family;
- requirements: in how many obtained runs each reference requirement is covered or partly covered,
  and in how many the two judges give it the same coverage, per family of subject;
- attempts: every failed attempt at a run, with the call and the finish reason it failed on;
- S-naive: whether the subject asked before it wrote, and whether its contract could be read;
- interviewing: questions, the answers that are exactly "I don't know.", and the follow-up ratio
  as each classifier reads it;
- agreement: on how many requirements the two judges give one coverage, on how many items one
  class, and how many items each classes as a user-visible addition. A contract with no item gives
  the judges nothing to differ on, and is left out.

Attempts are grouped by run as analysis/track-s-cost.py groups them. A run's judgements are those of
its completed attempt; a run with none has no score. Cost is in analysis/track-s-cost.py.

Usage: python3 -I analysis/track-s-report.py [--runs runs/track-s] [--without BR-24] [--json]
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("track_s_cost", Path(__file__).with_name("track-s-cost.py"))
cost = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cost)

REFERENCE = "trackS/brief-requirements.yaml"
OUTPUTS = {"judge": "judgement.json", "follow-up": "follow-ups.json"}
NO_ANSWER = "I don't know."
ADDITION = "user_visible"
FAILURE = re.compile(r"^(?P<where>.+)/(?P<call>\d+): finish reason (?P<reason>\w+)$")
VARIANTS = ("S-naive", "S-instructed")


def readings(records, mode):
    """(subject run name, scored) -> what a completed judge or follow-up run made of that run.

    Judgements against another reference than the brief-level one are left out. Two readings of one
    kind for one subject run stop the script: nothing here chooses between them.
    """
    found = {}
    for path, record in records.items():
        if record.get("parameters", {}).get("mode") != mode or record.get("status") != "completed":
            continue
        if mode == "judge" and REFERENCE not in record.get("inputSha256", {}):
            continue
        reading = json.loads((path / OUTPUTS[mode]).read_text())
        if "judged" not in reading:
            continue  # a calibration, not a reading of a subject run
        key = (Path(reading["judged"]["run"]).name, bool(reading["scored"]))
        if key in found:
            raise ValueError(f"{path.name}: a second {mode} reading of {key[0]} (scored: {key[1]})")
        found[key] = reading
    return found


def failure(name, record):
    """How a failed attempt failed: where, at which call, on which finish reason."""
    text = record.get("failure") or ""
    match = FAILURE.match(text)
    if not match:
        return {"attempt": name, "where": None, "call": None, "reason": text or record.get("status")}
    return {"attempt": name, "where": match["where"], "call": int(match["call"]), "reason": match["reason"]}


def score(judgement, without):
    """The figures of one judgement, and its recall over the reference less one requirement."""
    figures, graded = judgement["score"], judgement["judgement"]["requirements"]
    covered = sum(g["coverage"] == "covered" for r, g in graded.items() if r != without)
    return {
        "items": len(judgement["items"]),
        "covered": figures["covered"],
        "partial": figures["partial"],
        "recall": figures["recall"],
        "recall_without": covered / (len(graded) - (without in graded)),
        "precision": figures["precision"],
        "out_of_scope": figures["outOfScope"],
        "technical": figures["technical"],
    }


def agreement(scored, unscored):
    """On what the two judgements of one contract agree; nothing for a contract with no item."""
    ours, theirs = scored["judgement"], unscored["judgement"]
    if not ours["items"]:
        return None
    same = [r for r, g in ours["requirements"].items() if theirs["requirements"][r]["coverage"] == g["coverage"]]
    classes = {i: (g["class"], theirs["items"][i]["class"]) for i, g in ours["items"].items()}
    return {
        "requirements_same": sorted(same),
        "requirements": len(ours["requirements"]),
        "items_same": sum(a == b for a, b in classes.values()),
        "items": len(classes),
        "additions_scored": sum(a == ADDITION for a, _ in classes.values()),
        "additions_unscored": sum(b == ADDITION for _, b in classes.values()),
        "additions_both": sum(a == ADDITION and b == ADDITION for a, b in classes.values()),
    }


def interviewing(subject):
    """Questions asked and unanswered, and what the subject's own metrics say of its conversation."""
    naive = "exchanges" in subject
    interviews = subject.get("interviews", {})
    exchanges = subject["exchanges"] if naive else [e for i in interviews.values() for e in i["transcript"]]
    metrics = subject["metrics"]
    return {
        "questions": len(exchanges),
        "no_answer": sum(e["answer"] == NO_ANSWER for e in exchanges),
        "limit_reached": metrics.get("limitReached"),
        "interviews_at_limit": None if naive else sum(i["ending"] == "max_questions" for i in interviews.values()),
        "elicitation_initiated": metrics.get("elicitation_initiated"),
        "turns_before_first_artifact": metrics.get("turns_before_first_artifact"),
    }


def follow_up(reading):
    return None if reading is None else {"follow_ups": reading["followUps"], "of": reading["of"],
                                         "ratio": reading["follow_up_ratio"]}


def run_row(base, attempts, judgements, follow_ups, without):
    """One subject run: its attempts, and every reading of the attempt that completed."""
    first = attempts[0][1]
    row = {
        "run": base,
        "model": first["parameters"].get("subject_model"),
        "family": first["instruments"]["subject"]["provider"],
        "variant": cost.SUBJECT_MODES[first["parameters"]["mode"]],
        "attempts": len(attempts),
        "failures": [failure(p.name, r) for p, r in attempts if r.get("status") != "completed"],
        "completed": None,
    }
    done = [p for p, r in attempts if r.get("status") == "completed"]
    if not done:
        return row
    path = done[-1]
    subject = json.loads((path / "subject.json").read_text())
    scored, unscored = judgements.get((path.name, True)), judgements.get((path.name, False))
    row.update(
        completed=path.name,
        unreadable=subject["unreadable"],
        interviewing=interviewing(subject),
        scored=score(scored, without) if scored else None,
        unscored=score(unscored, without) if unscored else None,
        coverage={r: g["coverage"] for r, g in scored["judgement"]["requirements"].items()} if scored else None,
        agreement=agreement(scored, unscored) if scored and unscored else None,
        follow_up_scored=follow_up(follow_ups.get((path.name, True))),
        follow_up_unscored=follow_up(follow_ups.get((path.name, False))),
    )
    return row


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def subject_rows(rows):
    """Each subject in each variant: the means of its obtained runs, and its failures by reason."""
    groups = defaultdict(list)
    for row in rows:
        groups[(row["variant"], row["model"])].append(row)
    pooled = []
    for (variant, model), group in sorted(groups.items()):
        scored = [r["scored"] for r in group if r.get("scored")]
        unscored = [r["unscored"] for r in group if r.get("unscored")]
        reasons = Counter(f["reason"] for r in group for f in r["failures"])
        pooled.append({
            "variant": variant,
            "model": model,
            "runs": len(group),
            "obtained": sum(r["completed"] is not None for r in group),
            "attempts": sum(r["attempts"] for r in group),
            "failures": dict(sorted(reasons.items())),
            "mean_recall": mean(s["recall"] for s in scored),
            "mean_recall_without": mean(s["recall_without"] for s in scored),
            "mean_recall_unscored": mean(s["recall"] for s in unscored),
            "mean_precision": mean(s["precision"] for s in scored),
            "partial": sum(s["partial"] for s in scored),
            "out_of_scope": sum(s["out_of_scope"] for s in scored),
        })
    return pooled


def requirement_rows(rows):
    """Each reference requirement: the runs that cover it, and those the two judges grade alike."""
    table = defaultdict(lambda: {"covered": Counter(), "partial": Counter(), "agreed": Counter()})
    runs, judged_twice = Counter(), Counter()
    for row in rows:
        if not row.get("coverage"):
            continue
        runs[row["variant"]] += 1
        for requirement, coverage in row["coverage"].items():
            if coverage != "missing":
                table[requirement][coverage][row["variant"]] += 1
        if row["agreement"]:
            judged_twice[row["family"]] += 1
            for requirement in row["agreement"]["requirements_same"]:
                table[requirement]["agreed"][row["family"]] += 1
    return {"runs": dict(runs), "judged_twice": dict(judged_twice),
            "requirements": [{"requirement": r, **{k: dict(v) for k, v in table[r].items()}} for r in sorted(table)]}


def agreement_rows(rows):
    """Agreement of the two judges, pooled over the runs of each family of subject in each variant."""
    groups = defaultdict(list)
    for row in rows:
        if row.get("agreement"):
            groups[(row["family"], row["variant"])].append(row["agreement"])
    counted = ("requirements", "items", "items_same", "additions_scored", "additions_unscored", "additions_both")
    pooled = []
    for (family, variant), group in sorted(groups.items()):
        totals = {key: sum(a[key] for a in group) for key in counted}
        totals["requirements_same"] = sum(len(a["requirements_same"]) for a in group)
        pooled.append({"family": family, "variant": variant, "runs": len(group), **totals})
    return pooled


def figure(value, digits=2):
    return "-" if value is None else f"{value:.{digits}f}"


def share(part, whole):
    return f"{part} of {whole}" + (f" ({part / whole:.2f})" if whole else "")


def table(title, header, lines):
    print(f"{title}\n")
    print("| " + " | ".join(header) + " |")
    print("| " + " | ".join("---" for _ in header) + " |")
    for line in lines:
        print("| " + " | ".join(str(cell) for cell in line) + " |")
    print()


def attempts_text(row):
    return f"{row['attempts']} ({len(row['failures'])})"


def score_line(row, without_given):
    if row["completed"] is None:
        return [row["run"], row["variant"], attempts_text(row), "unobtainable"] + ["-"] * 9
    scored, unscored = row["scored"] or {}, row["unscored"] or {}
    return [row["run"], row["variant"], attempts_text(row), "unreadable" if row["unreadable"] else scored.get("items", "-"),
            figure(scored.get("recall")), figure(scored.get("recall_without")) if without_given else "-",
            scored.get("covered", "-"), scored.get("partial", "-"), figure(scored.get("precision")),
            scored.get("out_of_scope", "-"), scored.get("technical", "-"),
            figure(unscored.get("recall")), figure(unscored.get("precision"))]


def follow_up_text(reading):
    return "-" if reading is None else share(reading["follow_ups"], reading["of"])


def print_tables(rows, subjects, requirements, agreements, without):
    table("Scores of each run",
          ["Run", "Variant", "Attempts (failed)", "Items", "Recall", f"Recall without {without}", "Covered", "Partial",
           "Precision", "Out of scope", "Technical", "Unscored recall", "Unscored precision"],
          [score_line(row, without) for row in rows])
    table("Each subject in each variant",
          ["Variant", "Subject", "Runs obtained", "Attempts", "Failures", "Mean recall", f"without {without}",
           "Mean unscored recall", "Mean precision", "Partial", "Out of scope"],
          [[s["variant"], s["model"], f"{s['obtained']} of {s['runs']}", s["attempts"],
            ", ".join(f"{n} {reason}" for reason, n in s["failures"].items()) or "-",
            figure(s["mean_recall"]), figure(s["mean_recall_without"]), figure(s["mean_recall_unscored"]),
            figure(s["mean_precision"]), s["partial"], s["out_of_scope"]] for s in subjects])
    runs, twice = requirements["runs"], requirements["judged_twice"]
    families = sorted(twice)
    table("Each reference requirement",
          ["Requirement"]
          + [f"{kind} in {v} (of {runs.get(v, 0)} runs)" for v in VARIANTS for kind in ("Covered", "Partial")]
          + [f"Judges agree, {f} subjects (of {twice[f]} runs)" for f in families],
          [[r["requirement"]]
           + [r[kind].get(v, 0) for v in VARIANTS for kind in ("covered", "partial")]
           + [r["agreed"].get(f, 0) for f in families] for r in requirements["requirements"]])
    table("Failed attempts",
          ["Run", "Attempt", "Failed in", "At call", "Finish reason"],
          [[row["run"], f["attempt"], f["where"] or "-", f["call"] or "-", f["reason"]]
           for row in rows for f in row["failures"]])
    obtained = [row for row in rows if row["completed"]]
    table("S-naive: asking before writing",
          ["Run", "Asked first", "Turns before the first contract", "Questions", "Limit reached", "Contract"],
          [[row["run"], row["interviewing"]["elicitation_initiated"], row["interviewing"]["turns_before_first_artifact"],
            row["interviewing"]["questions"], row["interviewing"]["limit_reached"],
            "unreadable" if row["unreadable"] else "read"] for row in obtained if row["variant"] == "S-naive"])
    table("Interviewing",
          ["Run", "Variant", "Questions", f'"{NO_ANSWER}"', "Interviews ended at the limit", "Follow-ups (scored)",
           "Follow-ups (unscored)"],
          [[row["run"], row["variant"], row["interviewing"]["questions"],
            share(row["interviewing"]["no_answer"], row["interviewing"]["questions"]),
            "-" if row["interviewing"]["interviews_at_limit"] is None else row["interviewing"]["interviews_at_limit"],
            follow_up_text(row["follow_up_scored"]), follow_up_text(row["follow_up_unscored"])] for row in obtained])
    table("Agreement of the two judges on each run",
          ["Run", "Requirements with one coverage", "Items with one class", "Additions: scored judge", "unscored judge",
           "both"],
          [[row["run"], share(len(row["agreement"]["requirements_same"]), row["agreement"]["requirements"]),
            share(row["agreement"]["items_same"], row["agreement"]["items"]), row["agreement"]["additions_scored"],
            row["agreement"]["additions_unscored"], row["agreement"]["additions_both"]]
           for row in obtained if row["agreement"]])
    table("Agreement of the two judges, per family of subject",
          ["Subjects", "Variant", "Runs", "Requirements with one coverage", "Items with one class",
           "Additions: scored judge", "unscored judge", "both"],
          [[a["family"], a["variant"], a["runs"], share(a["requirements_same"], a["requirements"]),
            share(a["items_same"], a["items"]), a["additions_scored"], a["additions_unscored"], a["additions_both"]]
           for a in agreements])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--runs", default="runs/track-s")
    parser.add_argument("--without", default="BR-24", help="the requirement the second recall leaves out")
    parser.add_argument("--json", action="store_true", help="print JSON instead of tables")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    records = cost.load(cost.within(root, args.runs))
    judgements, follow_ups = readings(records, "judge"), readings(records, "follow-up")
    rows = [run_row(base, attempts, judgements, follow_ups, args.without)
            for base, attempts in sorted(cost.group_attempts(records).items())]
    subjects, requirements, agreements = subject_rows(rows), requirement_rows(rows), agreement_rows(rows)
    if args.json:
        json.dump({"runs": rows, "subjects": subjects, "requirements": requirements, "agreement": agreements,
                   "without": args.without}, sys.stdout, indent=1)
        print()
    else:
        print_tables(rows, subjects, requirements, agreements, args.without)


if __name__ == "__main__":
    main()
