"""Tests of harness/render_agent_brief.py on a synthetic contract; the real contract is not read.

Run from the repository root: python3 -I harness/test_render_agent_brief.py
"""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import yaml

SPEC = importlib.util.spec_from_file_location(
    "render_agent_brief", Path(__file__).with_name("render_agent_brief.py"))
brief = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(brief)

DOD = {"gates": [
    {"id": "DOD-A-01", "requirement": "A drone is read back.", "rationale": "records are kept",
     "motivating_arm": "none", "gate": True, "oracle_check": "check_api_one",
     "mutation_tests": ["M-01"], "reachable_without": ["graph_engine"]},
    {"id": "DOD-A-02", "requirement": "Described only. " + "It is long enough to wrap. " * 6,
     "gate": False, "oracle_check": "check_api_two", "mutation_tests": []},
]}
SCENARIOS = {"scenarios": [
    {"id": "REC-1", "behaviour": "The process is killed; the mission continues.",
     "gates": ["DOD-A-01"], "harness": {"signal": "SIGKILL", "pre_crash_state": "pre_dispatch"}},
    {"id": "REC-3", "behaviour": "The event is sent while the process is down.", "gates": [],
     "harness": {"external_event_redelivery": False}},
]}


def contract(root, dod=DOD):
    root = Path(root)
    for name in brief.COPIED:
        (root / name).write_text(f"content of {name}\n", encoding="utf-8")
    (root / "dod.yaml").write_text(yaml.safe_dump(dod), encoding="utf-8")
    (root / "failure-scenarios.yaml").write_text(yaml.safe_dump(SCENARIOS), encoding="utf-8")
    (root / "CONTRACT_VERSION").write_text("9.9.9\n", encoding="utf-8")
    (root / "arms.yaml").write_text("arms: []\n", encoding="utf-8")
    return root


class Render(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = contract(self.tmp.name)
        self.files = brief.render(self.root)

    def test_the_brief_holds_the_visible_files_and_nothing_else(self):
        expected = set(brief.COPIED) | {"dod.yaml", "failure-scenarios.yaml", "manifest.json"}
        self.assertEqual(set(self.files), expected)

    def test_a_copied_file_is_byte_for_byte_its_source(self):
        for name in brief.COPIED:
            self.assertEqual(self.files[name], (self.root / name).read_bytes())

    def test_a_page_loses_its_frontmatter_and_nothing_else(self):
        body = "# Profile\n\nThe drone flies.\n\n---\n\nA rule under a line.\n"
        (self.root / "domain-profile.md").write_text(
            "---\ntitle: Profile\nowning-repo: some-benchmark\n---\n\n" + body, encoding="utf-8")
        self.assertEqual(brief.render(self.root)["domain-profile.md"], body.encode("utf-8"))

    def test_a_frontmatter_block_that_never_closes_is_refused(self):
        (self.root / "domain-profile.md").write_text("---\ntitle: Profile\n", encoding="utf-8")
        with self.assertRaises(brief.BriefError):
            brief.render(self.root)

    def test_a_gate_keeps_its_id_and_requirement_only(self):
        dod = yaml.safe_load(self.files["dod.yaml"])
        self.assertEqual(dod, {"gates": [{"id": "DOD-A-01", "requirement": "A drone is read back."}]})

    def test_a_scenario_without_a_gate_is_left_out_and_harness_fields_are_dropped(self):
        scenarios = yaml.safe_load(self.files["failure-scenarios.yaml"])
        self.assertEqual(scenarios, {"scenarios": [
            {"id": "REC-1", "behaviour": "The process is killed; the mission continues."}]})

    def test_a_long_text_is_wrapped_and_read_back_unchanged(self):
        dod = {"gates": [dict(DOD["gates"][1], gate=True)]}
        files = brief.render(contract(self.tmp.name, dod))
        text = files["dod.yaml"].decode("utf-8")
        self.assertLessEqual(max(len(line) for line in text.splitlines()), 96)
        self.assertEqual(yaml.safe_load(text)["gates"][0]["requirement"],
                         " ".join(dod["gates"][0]["requirement"].split()))

    def test_the_manifest_hashes_every_file_and_the_brief(self):
        manifest = json.loads(self.files["manifest.json"])
        self.assertEqual(manifest["contractVersion"], "9.9.9")
        self.assertEqual(set(manifest["files"]), set(self.files) - {"manifest.json"})
        for name, digest in manifest["files"].items():
            self.assertEqual(digest, hashlib.sha256(self.files[name]).hexdigest())
        listing = "".join(f"{d}  {n}\n" for n, d in sorted(manifest["files"].items()))
        self.assertEqual(manifest["briefHash"], hashlib.sha256(listing.encode()).hexdigest())

    def test_the_brief_hash_changes_with_any_visible_file(self):
        before = json.loads(self.files["manifest.json"])["briefHash"]
        (self.root / "domain-model.yaml").write_text("changed\n", encoding="utf-8")
        self.assertNotEqual(json.loads(brief.render(self.root)["manifest.json"])["briefHash"], before)

    def test_a_change_of_hidden_metadata_leaves_the_brief_as_it_was(self):
        dod = {"gates": [dict(DOD["gates"][0], oracle_check="check_api_other", rationale="other")]}
        self.assertEqual(brief.render(contract(self.tmp.name, dod)), self.files)

    def test_a_requirement_that_names_a_mutant_or_a_check_is_refused(self):
        for text in ("Fails on M-12.", "Verified by check_api_one.", "Its motivating_arm is none."):
            root = contract(self.tmp.name, {"gates": [dict(DOD["gates"][0], requirement=text)]})
            with self.assertRaises(brief.BriefError):
                brief.render(root)

    def test_a_copied_file_that_names_a_check_is_refused(self):
        (self.root / "domain-profile.md").write_text("See check_api_one.\n", encoding="utf-8")
        with self.assertRaises(brief.BriefError):
            brief.render(self.root)


class Directory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = contract(self.tmp.name)
        self.out = self.root / "agent-brief"
        self.files = brief.render(self.root)
        brief.write(self.files, self.out)

    def test_a_written_brief_is_current(self):
        self.assertEqual(brief.differences(self.files, self.out), [])
        self.assertEqual(brief.run("check", self.root), 0)

    def test_an_edited_a_missing_and_a_foreign_file_are_reported(self):
        (self.out / "dod.yaml").write_text("gates: []\n", encoding="utf-8")
        (self.out / "domain-model.yaml").unlink()
        (self.out / "arms.yaml").write_text("arms: []\n", encoding="utf-8")
        self.assertEqual(brief.differences(self.files, self.out), [
            "missing: domain-model.yaml", "not part of the brief: arms.yaml",
            "differs from the render: dod.yaml"])
        self.assertEqual(brief.run("check", self.root), 1)

    def test_writing_removes_a_file_that_is_not_part_of_the_brief(self):
        (self.out / "arms.yaml").write_text("arms: []\n", encoding="utf-8")
        brief.write(self.files, self.out)
        self.assertEqual(brief.differences(self.files, self.out), [])

    def test_a_changed_contract_makes_the_written_brief_stale(self):
        (self.root / "expected-api.yaml").write_text("changed\n", encoding="utf-8")
        self.assertEqual(brief.run("check", self.root), 1)

    def test_a_brief_that_names_the_instrument_is_refused_with_every_mention(self):
        (self.root / "domain-profile.md").write_text(
            "The drone flies.\nAn arm may add one (D-17).\n", encoding="utf-8")
        with self.assertRaises(brief.BriefError) as refused:
            brief.render(self.root)
        self.assertIn("domain-profile.md:2: arm", str(refused.exception))
        self.assertIn("domain-profile.md:2: D-17", str(refused.exception))
        self.assertEqual(brief.run("check", self.root), 1)
        self.assertEqual(brief.run("write", self.root), 1)

    def test_words_of_the_domain_are_not_words_of_the_instrument(self):
        text = b"The drone is armed with a sensor; the simulator replays frames; a gate passes.\n"
        self.assertEqual(brief.vocabulary({"domain-profile.md": text}), [])


if __name__ == "__main__":
    unittest.main()
