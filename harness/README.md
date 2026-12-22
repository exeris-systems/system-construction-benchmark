# Harness

The target run flow is: `prepare → launch → execute → test → collect → DOD → archive`.

The run artifact layout is defined in §11 of the [program plan](../docs/program-plan.md). Integration with `exeris-agent-harness` will be designed after the contract and oracle formats are confirmed.

## Agent brief

[`render_agent_brief.py`](render_agent_brief.py) renders `contract/agent-brief/`, the projection of the contract that a construction agent is shown (§3.11 of the program plan, D-09, D-99, D-100). The directory is never edited by hand: after any change under `contract/`, run the render and commit its result. `--check` fails when the directory is not the render. The render refuses a brief that names the instrument and lists every mention, and it leaves out the frontmatter of a page (D-100). `manifest.json` gives the SHA-256 of every file and `briefHash`, the SHA-256 of the lines `<digest>  <file name>` in order of file name.
