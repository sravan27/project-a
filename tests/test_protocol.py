import pytest

from project_a.core.protocol import (
    AgentAction,
    AgentObservation,
    InformationScope,
    ObservationField,
)


def test_observation_rejects_duplicate_field_names() -> None:
    field_a = ObservationField(
        name="demand",
        value=4,
        scope=InformationScope.LOCAL,
    )
    field_b = ObservationField(
        name="demand",
        value=7,
        scope=InformationScope.ESTIMATED,
    )

    with pytest.raises(
        ValueError,
        match="Observation field names must be unique",
    ):
        AgentObservation(
            agent_id="agent-1",
            step=0,
            fields=(field_a, field_b),
        )


def test_observation_detects_privileged_information() -> None:
    observation = AgentObservation(
        agent_id="agent-1",
        step=3,
        fields=(
            ObservationField(
                name="global_capacity",
                value=10,
                scope=InformationScope.PRIVILEGED,
            ),
        ),
    )

    assert observation.contains_privileged_information()


def test_observation_without_privileged_information_is_safe() -> None:
    observation = AgentObservation(
        agent_id="agent-1",
        step=3,
        fields=(
            ObservationField(
                name="local_demand",
                value=4,
                scope=InformationScope.LOCAL,
            ),
        ),
    )

    assert not observation.contains_privileged_information()


def test_action_rejects_empty_action_type() -> None:
    with pytest.raises(ValueError, match="action_type cannot be empty"):
        AgentAction(
            agent_id="agent-1",
            action_type="",
        )


def test_observation_field_rejects_negative_age() -> None:
    with pytest.raises(ValueError, match="age_steps cannot be negative"):
        ObservationField(
            name="delayed_signal",
            value=2.5,
            scope=InformationScope.DELAYED,
            age_steps=-1,
        )