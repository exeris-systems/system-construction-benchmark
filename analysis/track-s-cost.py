#!/usr/bin/env python3
"""Cost of each Track S subject run, from the token usage its run record holds.

Reads every run under runs/track-s/ and prices each call with analysis/prices.json at the date the
call was made. A subject run's cost counts the subject's own calls only (in S-instructed, the
interviewer and the analyst); the persona answers for every subject alike and is left out. Judge and
follow-up runs are priced separately, as the cost of measuring, never as the subject's.

The score beside each run is the recall of its scored judgement against the brief-level reference
(trackS/brief-requirements.yaml). Attempts are grouped by run: `-r2`, `-r3`, ... are further
attempts at the same run, and a failed attempt costs what it spent.

A second table pools the runs of each subject in each variant: what all their attempts cost, the
requirements their scored judgements give as covered, and the cost of one covered requirement. A run
with no completed attempt adds its cost and no requirement, and is left out of the mean recall.

Usage: python3 -I analysis/track-s-cost.py [--runs runs/track-s] [--prices analysis/prices.json] [--json]
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SUBJECT_MODES = {"subject-naive": "S-naive", "subject-instructed": "S-instructed"}
ATTEMPT = re.compile(r"^(?P<base>.+?)(?:-r(?P<n>\d+))?$")
DATED = re.compile(r"^\d{4}-\d{2}-\d{2}-")


def price_for(prices, model, day):
    """The price entry for a model on a day: the first entry whose `until` is on or after it."""
    entries = prices["models"].get(model)
    if not entries:
        raise KeyError(f"no price for model {model}")
    for entry in entries:
        if "until" not in entry or day <= entry["until"]:
            return entry
    raise KeyError(f"no price for model {model} on {day}")


def following_price(prices, model):
    """The price entry with no `until`: the one that holds once every dated entry has ended."""
    entries = prices["models"].get(model)
    if not entries or "until" in entries[-1]:
        raise KeyError(f"no open-ended price for model {model}")
    return entries[-1]


def call_cost(prices, call, following=False):
    """USD for one call, from the provider's own usage report, at the price of its day.

    With `following`, at the model's open-ended price instead, whatever the day.
    """
    usage, model, day = call.get("usage") or {}, call["model"], call["time"][:10]
    entry = following_price(prices, model) if following else price_for(prices, model, day)
    if "promptTokenCount" in usage or "candidatesTokenCount" in usage:  # Gemini
        cached = usage.get("cachedContentTokenCount", 0)
        prompt = usage.get("promptTokenCount", 0) - cached
        output = usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
        tokens = {"input": prompt, "cache_read": cached, "output": output}
    else:  # Anthropic: output_tokens already include thinking
        if usage.get("cache_creation_input_tokens"):
            raise ValueError(f"{model}: cache writes have no price in prices.json")
        tokens = {"input": usage.get("input_tokens", 0),
                  "cache_read": usage.get("cache_read_input_tokens", 0),
                  "output": usage.get("output_tokens", 0)}
    rate = dict(entry)
    long_prompt = entry.get("long_prompt")
    if long_prompt and tokens["input"] + tokens["cache_read"] > long_prompt["above"]:
        rate.update(input=long_prompt["input"], output=long_prompt["output"])
    if tokens["cache_read"] and "cache_read" not in rate:
        raise ValueError(f"{model}: cache reads have no price in prices.json")
    return sum(tokens[k] * rate.get(k, 0) for k in tokens) / 1e6, tokens


def run_cost(prices, run, role, following=False):
    """USD and tokens of a run's calls by one role ('subject', 'judge')."""
    usd, totals = 0.0, defaultdict(int)
    for line in (run / "calls.jsonl").open():
        call = json.loads(line)
        if call.get("role") != role or call["call"] == "describe" or not call.get("usage"):
            continue
        cost, tokens = call_cost(prices, call, following)
        usd += cost
        for k, v in tokens.items():
            totals[k] += v
    return usd, dict(totals)


def load(runs):
    records = {}
    for path in sorted(runs.iterdir()):
        if (path / "run.json").is_file() and (path / "calls.jsonl").is_file():
            records[path] = json.loads((path / "run.json").read_text())
    return records


def scored_scores(records):
    """Subject run name -> score of its scored judgement against the brief-level reference."""
    scores = {}
    for path, record in records.items():
        if record.get("parameters", {}).get("mode") != "judge" or record.get("status") != "completed":
            continue
        if "trackS/brief-requirements.yaml" not in record.get("inputSha256", {}):
            continue  # not judged against the brief-level reference
        judgement = json.loads((path / "judgement.json").read_text())
        if judgement.get("scored"):
            scores[Path(judgement["judged"]["run"]).name] = judgement["score"]
    return scores


def within(root, given):
    """A path given on the command line, resolved, and refused unless it lies inside root."""
    path = (root / given).resolve()
    if not path.is_relative_to(root):
        sys.exit(f"{given}: outside the repository")
    return path


def group_attempts(records):
    """Subject run name without date and attempt suffix -> its attempts, oldest first."""
    groups = defaultdict(list)
    for path, record in records.items():
        if record.get("parameters", {}).get("mode") in SUBJECT_MODES:
            base = ATTEMPT.match(DATED.sub("", path.name)).group("base")
            groups[base].append((path, record))
    for attempts in groups.values():
        attempts.sort(key=lambda a: a[1].get("started", ""))
    return groups


def run_row(prices, scores, base, attempts):
    """One subject run: the cost of all its attempts, and the score of the one that completed."""
    params = attempts[0][1]["parameters"]
    usd, usd_following, tokens, completed = 0.0, 0.0, defaultdict(int), None
    for path, record in attempts:
        cost, used = run_cost(prices, path, "subject")
        usd += cost
        usd_following += run_cost(prices, path, "subject", following=True)[0]
        for kind, count in used.items():
            tokens[kind] += count
        if record.get("status") == "completed":
            completed = path
    score = scores.get(completed.name) if completed else None
    covered = score["covered"] if score else None
    return {
        "run": base,
        "model": params.get("subject_model"),
        "variant": SUBJECT_MODES[params["mode"]],
        "attempts": len(attempts),
        "failed": sum(r.get("status") != "completed" for _, r in attempts),
        "completed": completed.name if completed else None,
        "usd": round(usd, 4),
        "usd_following": round(usd_following, 4),
        "tokens": dict(tokens),
        "recall": score["recall"] if score else None,
        "covered": covered,
        "partial": score.get("partial") if score else None,
        "usd_per_covered": round(usd / covered, 4) if covered else None,
    }


def per_requirement(usd, requirements):
    return round(usd / requirements, 4) if requirements else None


def pooled_row(variant, model, rows):
    """The runs of one subject in one variant, pooled.

    Cost is that of every attempt at every run. Covered and partial requirements are summed over the
    runs that completed; a run with no completed attempt adds none, and has no recall. A completed
    run with no scored judgement leaves the group without a ratio.
    """
    obtained = [r for r in rows if r["completed"]]
    scored = [r for r in obtained if r["covered"] is not None]
    usd = sum(r["usd"] for r in rows)
    usd_following = sum(r["usd_following"] for r in rows)
    covered = sum(r["covered"] for r in scored)
    partial = sum(r["partial"] or 0 for r in scored)
    complete = len(scored) == len(obtained)
    return {
        "model": model,
        "variant": variant,
        "runs": len(rows),
        "obtained": len(obtained),
        "attempts": sum(r["attempts"] for r in rows),
        "failed": sum(r["failed"] for r in rows),
        "recalls": [round(r["recall"], 2) for r in scored],
        "mean_recall": round(sum(r["recall"] for r in scored) / len(scored), 4) if scored and complete else None,
        "usd": round(usd, 4),
        "usd_following": round(usd_following, 4),
        "covered": covered,
        "partial": partial,
        "usd_per_covered": per_requirement(usd, covered) if complete else None,
        "usd_per_covered_following": per_requirement(usd_following, covered) if complete else None,
        "usd_per_covered_half_partial": per_requirement(usd, covered + partial / 2) if complete else None,
    }


def pool(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["variant"], row["model"])].append(row)
    return [pooled_row(variant, model, group) for (variant, model), group in sorted(groups.items())]


def measuring_costs(prices, records):
    """(mode, judge model) -> USD of every judge and follow-up run."""
    totals = defaultdict(float)
    for path, record in records.items():
        mode = record.get("parameters", {}).get("mode")
        if mode in ("judge", "follow-up"):
            cost, _ = run_cost(prices, path, "judge")
            totals[(mode, record["parameters"].get("judge_model"))] += cost
    return totals


def recall_text(row):
    if row["completed"] is None:
        return "unobtainable"
    if row["recall"] is None:
        return "-"
    return f"{row['recall']:.2f}"


def figure(value, digits=3):
    return "-" if value is None else f"{value:.{digits}f}"


def print_pooled(pooled):
    print("| Variant | Subject | Runs obtained | Attempts (failed) | Recall of each | Mean recall | Subject USD "
          "| USD at the following price | Covered | Partial | USD per covered | at the following price "
          "| with a partial as a half |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in pooled:
        recalls = ", ".join(f"{r:.2f}" for r in row["recalls"]) or "-"
        print(f"| {row['variant']} | {row['model']} | {row['obtained']} of {row['runs']} "
              f"| {row['attempts']} ({row['failed']}) | {recalls} | {figure(row['mean_recall'], 2)} "
              f"| {row['usd']:.3f} | {row['usd_following']:.3f} | {row['covered']} | {row['partial']} "
              f"| {figure(row['usd_per_covered'])} | {figure(row['usd_per_covered_following'])} "
              f"| {figure(row['usd_per_covered_half_partial'])} |")
    print()


def print_tables(rows, pooled, measuring):
    print("| Run | Variant | Attempts (failed) | Subject USD | Recall (scored) | USD per covered |")
    print("| --- | --- | --- | --- | --- | --- |")
    for row in rows:
        per = "-" if row["usd_per_covered"] is None else f"{row['usd_per_covered']:.3f}"
        print(f"| {row['run']} | {row['variant']} | {row['attempts']} ({row['failed']}) | {row['usd']:.3f} "
              f"| {recall_text(row)} | {per} |")
    print()
    print_pooled(pooled)
    print("| Measuring | Judge | USD |")
    print("| --- | --- | --- |")
    for (mode, judge), usd in sorted(measuring.items()):
        print(f"| {mode} | {judge} | {usd:.3f} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--runs", default="runs/track-s")
    parser.add_argument("--prices", default="analysis/prices.json")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    runs = within(root, args.runs)
    prices = json.loads(within(root, args.prices).read_text())
    records = load(runs)
    scores = scored_scores(records)
    rows = [run_row(prices, scores, base, attempts) for base, attempts in sorted(group_attempts(records).items())]
    pooled = pool(rows)
    measuring = measuring_costs(prices, records)
    if args.json:
        json.dump({"subject_runs": rows,
                   "subjects": pooled,
                   "measuring": [{"mode": m, "judge": j, "usd": round(c, 4)} for (m, j), c in sorted(measuring.items())]},
                  sys.stdout, indent=1)
        print()
    else:
        print_tables(rows, pooled, measuring)


if __name__ == "__main__":
    main()
