import pytest

from project_a.envs.scheduling.generator import (
    SchedulingScenarioConfig,
    generate_scheduling_state,
)


def test_generator_is_deterministic_for_fixed_seed() -> None:
    first = generate_scheduling_state(seed=42)
    second = generate_scheduling_state(seed=42)

    assert first == second


def test_generator_changes_for_different_seeds() -> None:
    first = generate_scheduling_state(seed=1)
    second = generate_scheduling_state(seed=2)

    assert first != second


def test_generator_respects_configured_counts() -> None:
    config = SchedulingScenarioConfig(
        num_jobs=7,
        num_machines=2,
    )

    state = generate_scheduling_state(seed=9, config=config)

    assert len(state.jobs) == 7
    assert len(state.machines) == 2
    assert state.assignments == ()
    assert state.step == 0


def test_generated_jobs_respect_bounds() -> None:
    config = SchedulingScenarioConfig(
        num_jobs=50,
        horizon_steps=10,
        min_duration_steps=2,
        max_duration_steps=4,
        min_cpu_required=1,
        max_cpu_required=3,
        min_value=5.0,
        max_value=9.0,
        deadline_slack_min=2,
        deadline_slack_max=5,
    )

    state = generate_scheduling_state(seed=17, config=config)

    for job in state.jobs:
        assert 0 <= job.arrival_step < 10
        assert 2 <= job.duration_steps <= 4
        assert 1 <= job.cpu_required <= 3
        assert 5.0 <= job.value <= 9.0
        assert job.deadline_step >= (
            job.arrival_step
            + job.duration_steps
            + 2
        )
        assert job.deadline_step <= (
            job.arrival_step
            + job.duration_steps
            + 5
        )


def test_generated_machines_respect_capacity_bounds() -> None:
    config = SchedulingScenarioConfig(
        num_machines=10,
        min_machine_capacity=3,
        max_machine_capacity=6,
    )

    state = generate_scheduling_state(seed=22, config=config)

    for machine in state.machines:
        assert 3 <= machine.cpu_capacity <= 6


def test_config_rejects_invalid_probability() -> None:
    with pytest.raises(
        ValueError,
        match="preemptible_probability must be between 0 and 1",
    ):
        SchedulingScenarioConfig(preemptible_probability=1.5)


def test_config_rejects_inverted_duration_bounds() -> None:
    with pytest.raises(
        ValueError,
        match=(
            "max_duration_steps cannot be less than "
            "min_duration_steps"
        ),
    ):
        SchedulingScenarioConfig(
            min_duration_steps=5,
            max_duration_steps=2,
        )