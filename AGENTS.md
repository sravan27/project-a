# Project A Agent Rules

Recovery phrase:

PROJECT A: RETURN TO THE FROZEN CONTRACT.

## Before editing

1. Read FROZEN_CONTRACT.md.
2. State one bounded hypothesis.
3. State which files will change.
4. State the exact validation commands.

## Rules

- Work on Phase 1 only.
- Never modify FROZEN_CONTRACT.md without explicit human instruction.
- Never weaken, delete, skip or rewrite a failing test merely to pass.
- Never expose global or future state to decentralized policies.
- Never claim a scientific result.
- Make one conceptual change per commit.
- Record failed experiments.
- Tests and deterministic evaluators decide success, not the model.

## Forbidden during Phase 1

- LLM calls from project code
- Reinforcement learning
- Symbolic search
- MCP dependencies
- Web interface
- Hidden-domain optimization
- Autonomous indefinite loops
