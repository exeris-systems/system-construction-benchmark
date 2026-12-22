"""Renders the agent brief: the projection of contract/ that a construction agent is shown.

Run from the repository root:

    python3 -I harness/render_agent_brief.py               write contract/agent-brief/
    python3 -I harness/render_agent_brief.py --check       fail when the directory is not the render

The brief is the whole of what docs/decision-register.md D-09 makes visible, and nothing else:
seven files are copied byte for byte, a DOD item keeps its id and requirement, and a failure
scenario keeps its id and behaviour. A scenario that no gate checks is a control of the harness and
is left out (D-99). A page loses its frontmatter, which describes the document to the repository,
and a brief that names the instrument is refused, with every mention listed (D-100). manifest.json gives the SHA-256 of every file and the hash of the brief.
"""
import argparse
import hashlib
import json
import re
import sys
import textwrap
from pathlib import Path

import yaml

COPIED = (
    "domain-profile.md",
    "system-requirements.yaml",
    "domain-model.yaml",
    "expected-api.yaml",
    "external-api.yaml",
    "expected-events.yaml",
    "anti-requirements.md",
)
MANIFEST = "manifest.json"
# The render reads and writes one place only, fixed by where this file is, so no argument can point
# it at another directory.
CONTRACT = Path(__file__).resolve().parent.parent / "contract"
# Fields of dod.yaml and failure-scenarios.yaml that are metadata of the instrument.
HIDDEN_FIELDS = (
    "oracle_check", "mutation_tests", "motivating_arm", "reachable_without", "rationale",
    "selector_policy", "observable_via", "time_dependent", "pre_crash_state",
    "external_event_redelivery", "state_census",
)
MUTANT_ID = re.compile(r"\bM-\d+\b")
# Words that describe the instrument, not the system an agent builds.
VOCABULARY = re.compile(
    r"\b(arms?|harness|oracle|mutants?|Track ?S|personas?|D-agent|D-floor|campaign|benchmark|"
    r"instruments?|program plan|decision register|D-\d+)\b", re.IGNORECASE)


class BriefError(Exception):
    """The contract cannot be rendered into a brief that D-09 allows."""


def _block(key, text, indent):
    """One `key: >-` scalar, wrapped the same way whatever library version runs the render."""
    pad = " " * (indent + 2)
    body = textwrap.fill(" ".join(text.split()), width=96, initial_indent=pad,
                         subsequent_indent=pad, break_long_words=False, break_on_hyphens=False)
    return f"{' ' * indent}{key}: >-\n{body}\n"


def _items(root, items, text_key):
    out = [f"{root}:\n"]
    for item in items:
        out.append(f"  - id: {item['id']}\n")
        out.append(_block(text_key, item[text_key], 4))
    return "".join(out)


def _page(data):
    """A page without its frontmatter: the block between the two `---` lines that open it."""
    if not data.startswith(b"---\n"):
        return data
    end = data.find(b"\n---\n", 3)
    if end < 0:
        raise BriefError("a page opens a frontmatter block and never closes it")
    return data[end + 5:].lstrip(b"\n")


def render(contract):
    """Returns {file name: bytes} for the brief of the contract directory `contract`."""
    contract = Path(contract)
    files = {name: (contract / name).read_bytes() for name in COPIED}
    files.update({name: _page(data) for name, data in files.items() if name.endswith(".md")})

    dod = yaml.safe_load((contract / "dod.yaml").read_text(encoding="utf-8"))
    gates = [g for g in dod["gates"] if g.get("gate") is True]
    files["dod.yaml"] = _items("gates", gates, "requirement").encode("utf-8")

    scenarios = yaml.safe_load((contract / "failure-scenarios.yaml").read_text(encoding="utf-8"))
    checked = [s for s in scenarios["scenarios"] if s.get("gates")]
    files["failure-scenarios.yaml"] = _items("scenarios", checked, "behaviour").encode("utf-8")

    checks = {g["oracle_check"] for g in dod["gates"] if g.get("oracle_check")}
    for name, data in files.items():
        text = data.decode("utf-8")
        leaked = sorted({c for c in checks if c in text}
                        | {f for f in HIDDEN_FIELDS if re.search(rf"\b{f}\b", text)}
                        | set(MUTANT_ID.findall(text)))
        if leaked:
            raise BriefError(f"{name} would show instrument metadata: {', '.join(leaked)}")
    named = vocabulary(files)
    if named:
        mentions = "".join(f"\n  {name}:{number}: {word}" for name, number, word in named)
        raise BriefError(f"the brief would name the instrument:{mentions}")

    digests = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
    listing = "".join(f"{digest}  {name}\n" for name, digest in digests.items())
    manifest = {
        "contractVersion": (contract / "CONTRACT_VERSION").read_text(encoding="utf-8").strip(),
        "briefHash": hashlib.sha256(listing.encode("utf-8")).hexdigest(),
        "files": digests,
    }
    files[MANIFEST] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    return files


def differences(files, target):
    """What makes the directory `target` differ from the render `files`; empty when it is current."""
    target = Path(target)
    found = {p.name for p in target.iterdir()} if target.is_dir() else set()
    out = [f"missing: {n}" for n in sorted(set(files) - found)]
    out += [f"not part of the brief: {n}" for n in sorted(found - set(files))]
    out += [f"differs from the render: {n}" for n in sorted(set(files) & found)
            if (target / n).read_bytes() != files[n]]
    return out


def write(files, target):
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    for stale in target.iterdir():
        if stale.name not in files and stale.is_file():
            stale.unlink()
    for name, data in files.items():
        (target / name).write_bytes(data)


def vocabulary(files):
    """Lines of the brief that name the instrument, as (file, line number, word)."""
    hits = []
    for name, data in sorted(files.items()):
        for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
            hits += [(name, number, m.group(0)) for m in VOCABULARY.finditer(line)]
    return hits


def run(mode, contract):
    """Does what `mode` names on the contract directory `contract`; returns the exit status."""
    out = Path(contract) / "agent-brief"
    try:
        files = render(contract)
    except BriefError as error:
        print(f"FAIL: {error}")
        return 1
    if mode == "check":
        diff = differences(files, out)
        for line in diff:
            print(line)
        print("FAIL: the agent brief is not the render of the contract" if diff
              else "OK: the agent brief is the render of the contract")
        return 1 if diff else 0
    write(files, out)
    print(f"wrote {len(files)} files to contract/agent-brief")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", dest="mode", action="store_const", const="check", default="write")
    return run(parser.parse_args().mode, CONTRACT)


if __name__ == "__main__":
    sys.exit(main())
