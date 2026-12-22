# Oracle mutants

Every gated DOD point receives a deliberately broken implementation. The set is listed in [`mutants.yaml`](mutants.yaml), each mutant with the gates that must fail on it; §4.5 of the [program plan](../docs/program-plan.md) sets the rule, and the [Phase 1 plan](../docs/phase-1-plan.md) builds the set gate group by gate group.

A mutant must not be used as the reference implementation, nor may its defect be chosen after inspecting an arm's result.
