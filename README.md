Project A

Project A is a research benchmark for discovering compact, interpretable decentralized coordination mechanisms that transfer across structurally different resource-allocation environments.

The project is currently focused on building a trustworthy deterministic benchmark kernel before attempting policy discovery or scientific claims.

Research objective

The long-term objective is to identify a small family of decentralized coordination mechanisms that:

* use only explicitly permitted local, neighbouring, delayed, or estimated information;
* remain interpretable;
* respect capacity and conservation constraints;
* transfer across semantically different resource-allocation domains;
* can be evaluated through deterministic, reproducible experiments.

Initial environments:

1. Dynamic heterogeneous job scheduling
2. Disrupted multi-location inventory allocation
3. Congested network routing

A later held-out environment will test transfer to intermittent energy balancing.

Current status

Phase 1: benchmark kernel.

Implemented:

* shared typed observation and action protocol;
* explicit information-scope representation;
* shared decentralized environment interface;
* deterministic scheduling scenario generation;
* immutable scheduling state models;
* scheduling action validation;
* deterministic scheduling transition logic;
* unit tests, type checking, and linting.

Not yet implemented:

* benchmark baselines;
* benchmark CLI;
* inventory and routing environments;
* symbolic policy discovery;
* cross-domain transfer experiments;
* scientific claims.

Design principles

* Deterministic replay under fixed seeds
* Explicit local-information boundaries
* No future-information leakage
* Capacity and conservation invariants
* Valid action masks
* Bounded communication
* Reproducible metrics
* Domain-independent policy interfaces
* Domain-specific environment dynamics

Tests and deterministic evaluators determine whether an implementation is correct. Model-generated claims do not.

Development

Project A uses Python 3.12 and uv.

Install dependencies:

uv sync

Run tests:

uv run pytest -q

Run linting:

uv run ruff check .

Run static type checking:

uv run mypy src tests

Run all validation:

uv run pytest -q
uv run ruff check .
uv run mypy src tests

Repository structure

src/project_a/core/             Shared protocols and benchmark infrastructure
src/project_a/envs/             Domain-specific environments
src/project_a/policies/         Baseline and discovered policies
tests/                          Deterministic and property-based tests
docs/                           Research and design documentation
experiments/                    Bounded experiment definitions
results/                        Reproducible result outputs

Research status

This repository is under active development.

The presence of an implementation, experiment, or result does not constitute a scientific claim. Cross-domain generality, transfer performance, and theoretical properties must be established through controlled evaluation.

License

Licensed under the Apache License, Version 2.0.
