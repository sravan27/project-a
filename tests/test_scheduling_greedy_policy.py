import pytest

from project_a.core.protocol import (
    AgentObservation,
    InformationScope,
    ObservationField,
)
from project_a.policies.scheduling_greedy import GreedySchedulingPolicy


def make_observation(is_running: bool) -> AgentObservation:
    return AgentObservation(
        agent_id="job-1",
        step=0,
        fields=(
            ObservationField(
                name="is_running",
                value=is_running,
                scope=InformationScope.LOCAL,
            ),
        ),
    )


def test_policy_starts_waiting_job() -> None:
    policy = GreedySchedulingPolicy("machine-1")

    action = policy.act(make_observation(False))

    assert action.action_type == "start"
    assert action.target_id == "machine-1"


def test_policy_noops_running_job() -> None:
    policy = GreedySchedulingPolicy("machine-1")

    action = policy.act(make_observation(True))

    assert action.action_type == "noop"
    assert action.target_id is None


def test_policy_rejects_empty_machine_id() -> None:
    with pytest.raises(ValueError, match="machine_id cannot be empty"):
        GreedySchedulingPolicy("")


def test_policy_rejects_missing_running_field() -> None:
    policy = GreedySchedulingPolicy("machine-1")
    observation = AgentObservation(
        agent_id="job-1",
        step=0,
        fields=(),
    )

    with pytest.raises(
        ValueError,
        match="observation is missing required field",
    ):
        policy.act(observation)


def test_policy_rejects_non_boolean_running_field() -> None:
    policy = GreedySchedulingPolicy("machine-1")
    observation = AgentObservation(
        agent_id="job-1",
        step=0,
        fields=(
            ObservationField(
                name="is_running",
                value="false",
                scope=InformationScope.LOCAL,
            ),
        ),
    )

    with pytest.raises(TypeError, match="is_running must be a bool"):
        policy.act(observation)