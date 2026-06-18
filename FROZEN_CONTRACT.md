# Project A Frozen Contract — Phase 1

## Mission

Build a trustworthy benchmark kernel for testing compact,
interpretable decentralized coordination mechanisms across
structurally different resource-allocation environments.

## Phase 1 environments

1. Dynamic heterogeneous job scheduling
2. Disrupted multi-location inventory allocation
3. Congested network routing

## Held-out environment

Intermittent energy balancing.

The held-out environment must not influence policy development or
candidate selection during Phase 1.

## Required properties

- Deterministic replay under fixed seeds
- Explicit local-information boundaries
- No future-information leakage
- Capacity and conservation invariants
- Valid action masks
- Bounded communication
- Reproducible metrics
- Domain-independent policy protocol
- Domain-specific environment dynamics

## Phase 1 exclusions

No:

- Reinforcement learning
- Symbolic program search
- LLM integration inside benchmark code
- Public interface
- Scientific claims
- Autonomous indefinite research loop

## Exit criteria

- Three validated environments
- Shared typed protocol
- Required baseline policies
- Property-based tests
- Reproducible benchmark CLI
- Baseline report
- All tests, type checks and lint checks passing
