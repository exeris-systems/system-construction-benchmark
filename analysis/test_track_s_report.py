"""Tests of analysis/track-s-report.py on synthetic run records; no committed run is read.

Run from the repository root: python3 -I analysis/test_track_s_report.py
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("track_s_report", Path(__file__).with_name("track-s-report.py"))
report = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(report)

REFERENCE = {report.REFERENCE: "hash"}


def judgement(run, scored, coverage, classes):
    """A judgement of `run`: coverage per requirement, class per item."""
    covered = sum(c == "covered" for c in coverage.values())
    reference = sum(c == "reference" for c in classes.values())
    counted = sum(c != "technical" for c in classes.values())
    return {
        "judged": {"run": f"runs/track-s/{run}"},
        "scored": scored,
        "items": [{"id": i} for i in classes],
        "score": {"covered": covered, "partial": sum(c == "partial" for c in coverage.values()),
                  "of": len(coverage), "recall": covered / len(coverage),
                  "precision": reference / counted if counted else None,
                  "outOfScope": sum(c == "user_visible" for c in classes.values()),
                  "technical": sum(c == "technical" for c in classes.values())},
        "judgement": {"requirements": {r: {"coverage": c} for r, c in coverage.items()},
                      "items": {i: {"class": c} for i, c in classes.items()}},
    }


class Records:
    """Run records written under a temporary directory."""

    def __init__(self, root):
        self.root = Path(root)

    def write(self, name, mode, status="completed", inputs=None, failure=None, **files):
        run = self.root / name
        run.mkdir()
        record = {"status": status, "started": name, "inputSha256": inputs or {},
                  "parameters": {"mode": mode, "subject_model": "model-a"},
                  "instruments": {"subject": {"provider": "family-a"}}}
        if failure:
            record["failure"] = failure
        (run / "run.json").write_text(json.dumps(record))
        (run / "calls.jsonl").write_text("")
        for file, content in files.items():
            (run / f"{file.replace('_', '-')}.json").write_text(json.dumps(content))

    def subject(self, name, exchanges, **more):
        subject = {"exchanges": exchanges, "unreadable": False,
                   "metrics": {"elicitation_initiated": True, "turns_before_first_artifact": len(exchanges),
                               "limitReached": False}}
        self.write(name, "subject-naive", subject=subject, **more)

    def rows(self, without="BR-2"):
        records = report.cost.load(self.root)
        judgements, follow_ups = report.readings(records, "judge"), report.readings(records, "follow-up")
        return [report.run_row(base, attempts, judgements, follow_ups, without)
                for base, attempts in sorted(report.cost.group_attempts(records).items())]


class ReadingsTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.records = Records(self.dir.name)

    def test_a_judgement_against_another_reference_is_left_out(self):
        self.records.write("2026-01-01-judge-x-1", "judge",
                           judgement=judgement("2026-01-01-subject-naive-a-1", True, {"BR-1": "covered"}, {}))
        self.assertEqual(report.readings(report.cost.load(self.records.root), "judge"), {})

    def test_a_judgement_that_did_not_complete_is_left_out(self):
        self.records.write("2026-01-01-judge-x-1", "judge", status="failed", inputs=REFERENCE)
        self.assertEqual(report.readings(report.cost.load(self.records.root), "judge"), {})

    def test_a_calibration_is_not_a_reading_of_a_subject_run(self):
        self.records.write("2026-01-01-judge-control-x", "judge", inputs=REFERENCE, judgement={"mutants": []})
        self.assertEqual(report.readings(report.cost.load(self.records.root), "judge"), {})

    def test_a_second_scored_judgement_of_one_run_stops(self):
        for name in ("2026-01-01-judge-x-1", "2026-01-02-judge-x-1"):
            self.records.write(name, "judge", inputs=REFERENCE,
                               judgement=judgement("2026-01-01-subject-naive-a-1", True, {"BR-1": "covered"}, {}))
        with self.assertRaises(ValueError):
            report.readings(report.cost.load(self.records.root), "judge")

    def test_scored_and_unscored_judgements_of_one_run_are_kept_apart(self):
        for name, scored in (("2026-01-01-judge-x-1", True), ("2026-01-01-judge-y-1", False)):
            self.records.write(name, "judge", inputs=REFERENCE,
                               judgement=judgement("2026-01-01-subject-naive-a-1", scored, {"BR-1": "covered"}, {}))
        found = report.readings(report.cost.load(self.records.root), "judge")
        self.assertEqual(set(found), {("2026-01-01-subject-naive-a-1", True), ("2026-01-01-subject-naive-a-1", False)})


class ScoreTest(unittest.TestCase):
    def test_the_second_recall_leaves_the_requirement_out_of_both_counts(self):
        coverage = {"BR-1": "covered", "BR-2": "covered", "BR-3": "missing", "BR-4": "partial"}
        figures = report.score(judgement("run", True, coverage, {"DR-1": "reference"}), "BR-2")
        self.assertAlmostEqual(figures["recall"], 2 / 4)
        self.assertAlmostEqual(figures["recall_without"], 1 / 3)

    def test_a_requirement_the_reference_does_not_hold_changes_nothing(self):
        figures = report.score(judgement("run", True, {"BR-1": "covered", "BR-3": "missing"}, {}), "BR-2")
        self.assertAlmostEqual(figures["recall_without"], 1 / 2)


class AgreementTest(unittest.TestCase):
    def test_requirements_and_items_are_compared_one_by_one(self):
        ours = judgement("run", True, {"BR-1": "covered", "BR-2": "partial", "BR-3": "missing"},
                         {"DR-1": "reference", "DR-2": "user_visible", "DR-3": "user_visible", "DR-4": "other"})
        theirs = judgement("run", False, {"BR-1": "covered", "BR-2": "missing", "BR-3": "missing"},
                           {"DR-1": "reference", "DR-2": "user_visible", "DR-3": "other", "DR-4": "user_visible"})
        found = report.agreement(ours, theirs)
        self.assertEqual(found["requirements_same"], ["BR-1", "BR-3"])
        self.assertEqual((found["items_same"], found["items"]), (2, 4))
        self.assertEqual((found["additions_scored"], found["additions_unscored"], found["additions_both"]), (2, 2, 1))

    def test_a_contract_with_no_item_has_no_agreement(self):
        empty = judgement("run", True, {"BR-1": "missing"}, {})
        self.assertIsNone(report.agreement(empty, empty))


class FailureTest(unittest.TestCase):
    def test_a_finish_reason_is_read_with_its_place_and_call(self):
        found = report.failure("a-r2", {"failure": "interviewer/desk/13: finish reason MALFORMED_RESPONSE"})
        self.assertEqual(found, {"attempt": "a-r2", "where": "interviewer/desk", "call": 13,
                                 "reason": "MALFORMED_RESPONSE"})

    def test_another_failure_is_kept_as_written(self):
        found = report.failure("a", {"status": "failed", "failure": "HTTP 500"})
        self.assertEqual((found["where"], found["call"], found["reason"]), (None, None, "HTTP 500"))


class RunTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.records = Records(self.dir.name)

    def test_the_readings_are_those_of_the_attempt_that_completed(self):
        self.records.write("2026-01-01-subject-naive-a-1", "subject-naive", status="failed",
                           failure="subject/7: finish reason MALFORMED_RESPONSE")
        self.records.subject("2026-01-02-subject-naive-a-1-r2",
                             [{"answer": report.NO_ANSWER}, {"answer": "I don't know who decides."}, {"answer": "Yes."}])
        coverage = {"BR-1": "covered", "BR-2": "covered", "BR-3": "missing"}
        self.records.write("2026-01-02-judge-x-1", "judge", inputs=REFERENCE,
                           judgement=judgement("2026-01-02-subject-naive-a-1-r2", True, coverage, {"DR-1": "reference"}))
        self.records.write("2026-01-02-follow-up-x-1", "follow-up", follow_ups={
            "judged": {"run": "runs/track-s/2026-01-02-subject-naive-a-1-r2"}, "scored": True,
            "followUps": 1, "of": 2, "follow_up_ratio": 0.5})
        (row,) = self.records.rows()
        self.assertEqual(row["completed"], "2026-01-02-subject-naive-a-1-r2")
        self.assertEqual([f["reason"] for f in row["failures"]], ["MALFORMED_RESPONSE"])
        self.assertAlmostEqual(row["scored"]["recall_without"], 1 / 2)
        self.assertEqual((row["interviewing"]["questions"], row["interviewing"]["no_answer"]), (3, 1))
        self.assertEqual(row["follow_up_scored"], {"follow_ups": 1, "of": 2, "ratio": 0.5})
        self.assertIsNone(row["unscored"])
        self.assertIsNone(row["agreement"])

    def test_a_run_with_no_completed_attempt_has_its_failures_and_no_reading(self):
        for name in ("2026-01-01-subject-naive-a-1", "2026-01-01-subject-naive-a-1-r2"):
            self.records.write(name, "subject-naive", status="failed", failure="subject/5: finish reason MAX_TOKENS")
        (row,) = self.records.rows()
        self.assertIsNone(row["completed"])
        self.assertEqual(len(row["failures"]), 2)
        (subject,) = report.subject_rows([row])
        self.assertEqual((subject["obtained"], subject["failures"], subject["mean_recall"]),
                         (0, {"MAX_TOKENS": 2}, None))

    def test_an_interview_counts_the_questions_of_every_role(self):
        interviews = {"desk": {"ending": "max_questions", "transcript": [{"answer": report.NO_ANSWER}]},
                      "technician": {"ending": "ended_by_interviewer", "transcript": [{"answer": "Yes."}] * 2}}
        found = report.interviewing({"interviews": interviews, "metrics": {"limitReached": True}})
        self.assertEqual((found["questions"], found["no_answer"], found["interviews_at_limit"]), (3, 1, 1))


class PoolTest(unittest.TestCase):
    def row(self, variant, family, coverage, same=None, recall=0.5):
        scored = {"recall": recall, "recall_without": recall, "precision": None, "partial": 1, "out_of_scope": 2}
        agreed = None if same is None else {
            "requirements_same": same, "requirements": len(coverage), "items_same": 1, "items": 2,
            "additions_scored": 1, "additions_unscored": 0, "additions_both": 0}
        return {"variant": variant, "model": "model-a", "family": family, "completed": "x", "attempts": 1,
                "failures": [], "scored": scored, "unscored": None, "coverage": coverage, "agreement": agreed}

    def test_a_requirement_counts_the_runs_that_cover_it_per_variant(self):
        rows = [self.row("S-naive", "a", {"BR-1": "covered", "BR-2": "partial"}, same=["BR-1"]),
                self.row("S-naive", "a", {"BR-1": "covered", "BR-2": "missing"}),
                self.row("S-instructed", "b", {"BR-1": "missing", "BR-2": "covered"}, same=["BR-1", "BR-2"])]
        found = report.requirement_rows(rows)
        self.assertEqual(found["runs"], {"S-naive": 2, "S-instructed": 1})
        self.assertEqual(found["judged_twice"], {"a": 1, "b": 1})
        first, second = found["requirements"]
        self.assertEqual(first["covered"], {"S-naive": 2})
        self.assertEqual(first["agreed"], {"a": 1, "b": 1})
        self.assertEqual((second["covered"], second["partial"]), ({"S-instructed": 1}, {"S-naive": 1}))

    def test_agreement_is_summed_over_the_runs_of_a_family_in_a_variant(self):
        rows = [self.row("S-naive", "a", {"BR-1": "covered", "BR-2": "partial"}, same=["BR-1"]),
                self.row("S-naive", "a", {"BR-1": "covered", "BR-2": "partial"}, same=["BR-1", "BR-2"]),
                self.row("S-naive", "a", {"BR-1": "covered", "BR-2": "partial"})]
        (found,) = report.agreement_rows(rows)
        self.assertEqual((found["runs"], found["requirements_same"], found["requirements"]), (2, 3, 4))
        self.assertEqual((found["items_same"], found["items"], found["additions_scored"]), (2, 4, 2))

    def test_a_mean_leaves_out_the_runs_that_have_no_figure(self):
        rows = [self.row("S-naive", "a", {}, recall=0.2), self.row("S-naive", "a", {}, recall=0.6)]
        (subject,) = report.subject_rows(rows)
        self.assertAlmostEqual(subject["mean_recall"], 0.4)
        self.assertIsNone(subject["mean_precision"])
        self.assertEqual((subject["partial"], subject["out_of_scope"]), (2, 4))


if __name__ == "__main__":
    unittest.main()
