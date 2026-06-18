import pytest
from project_a.core.protocol import AgentAction
from project_a.envs.scheduling.environment import SchedulingEnvironment
from project_a.envs.scheduling.generator import SchedulingScenarioConfig
from project_a.envs.scheduling.state import JobStatus
def make_environment() -> SchedulingEnvironment:
    """Create a deterministic one-job environment."""
    return SchedulingEnvironment(
        SchedulingScenarioConfig(
            num_jobs=1,
            num_machines=1,
            horizon_steps=1,
            min_duration_steps=2,
            max_duration_steps=2,
            min_cpu_required=1,
            max_cpu_required=1,
            min_machine_capacity=2,
            max_machine_capacity=2,
            min_value=10.0,
            max_value=10.0,
            deadline_slack_min=3,
            deadline_slack_max=3,
            preemptible_probability=1.0,
        )
    )
def test_reset_is_deterministic() -> None:
    environment = make_environment()
    first_observations = environment.reset(seed=12)
    first_state = environment.state
    second_observations = environment.reset(seed=12)
    second_state = environment.state
    assert first_observations == second_observations
    assert first_state == second_state
def test_start_action_assigns_job() -> None:
    environment = make_environment()
    environment.reset(seed=3)
    job = environment.state.jobs[0]
    machine = environment.state.machines[0]
    result = environment.step(
        (
            AgentAction(
                agent_id=job.job_id,
                action_type="start",
                target_id=machine.machine_id,
            ),
        )
    )
    assert environment.step_count == 1
    assert len(environment.state.assignments) == 1
    assert environment.state.jobs[0].status is JobStatus.RUNNING
    assert result.metrics["running_jobs"] == 1.0
def test_running_job_completes_after_duration() -> None:
    environment = make_environment()
    environment.reset(seed=3)
    job = environment.state.jobs[0]
    machine = environment.state.machines[0]
    environment.step(
        (
            AgentAction(
                agent_id=job.job_id,
                action_type="start",
                target_id=machine.machine_id,
            ),
        )
    )
    result = environment.step(
        (
            AgentAction(
                agent_id=job.job_id,
                action_type="noop",
            ),
        )
    )
    assert environment.state.jobs[0].status is JobStatus.COMPLETED
    assert environment.state.assignments == ()
    assert result.metrics["completed_jobs"] == 1.0
    assert result.metrics["running_jobs"] == 0.0
    assert result.rewards[job.job_id] == job.value
    assert result.terminated is True
def test_unknown_action_type_is_rejected() -> None:
    environment = make_environment()
    environment.reset(seed=1)
    job = environment.state.jobs[0]
    with pytest.raises(
        ValueError,
        match="unsupported scheduling action",
    ):
        environment.step(
            (
                AgentAction(
                    agent_id=job.job_id,
                    action_type="teleport",
                ),
            )
        )
def test_start_requires_target_id() -> None:
    environment = make_environment()
    environment.reset(seed=1)
    job = environment.state.jobs[0]
    with pytest.raises(
        ValueError,
        match="START action requires target_id",
    ):
        environment.step(
            (
                AgentAction(
                    agent_id=job.job_id,
                    action_type="start",
                ),
            )
        )
def test_observations_contain_no_privileged_fields() -> None:
    environment = make_environment()
    observations = environment.reset(seed=5)
    assert len(observations) == 1
    for observation in observations:
        assert not observation.contains_privileged_information()
def test_reset_observation_contains_expected_local_fields() -> None:
    environment = make_environment()
    observations = environment.reset(seed=5)
    observation = observations[0]
    field_names = {
        field.name
        for field in observation.fields
    }
    assert field_names == {
        "remaining_steps",
        "cpu_required",
        "deadline_step",
        "value",
        "is_running",
    }
def test_preempt_returns_running_job_to_waiting() -> None:
    environment = make_environment()
    environment.reset(seed=3)
    job = environment.state.jobs[0]
    machine = environment.state.machines[0]
    environment.step(
        (
            AgentAction(
                agent_id=job.job_id,
                action_type="start",
                target_id=machine.machine_id,
            ),
        )
    )
    environment.step(
        (
            AgentAction(
                agent_id=job.job_id,
                action_type="preempt",
            ),
        )
    )
    assert environment.state.jobs[0].status is JobStatus.WAITING
    assert environment.state.assignments == ()