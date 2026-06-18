from dataclasses import dataclass

from project_a.core.environment import DecentralizedEnvironment
from project_a.core.protocol import (
    AgentAction,
    AgentObservation,
    InformationScope,
    ObservationField,
    StepResult,
)


@dataclass(frozen=True)
class DummyState:
    value: int


class DummyEnvironment:
    def __init__(self) -> None:
        self._state = DummyState(value=0)
        self._step_count = 0

    @property
    def state(self) -> DummyState:
        return self._state

    @property
    def step_count(self) -> int:
        return self._step_count

    def reset(self, seed: int) -> tuple[AgentObservation, ...]:
        self._state = DummyState(value=seed)
        self._step_count = 0
        return self.observations()

    def observations(self) -> tuple[AgentObservation, ...]:
        return (
            AgentObservation(
                agent_id="agent-1",
                step=self._step_count,
                fields=(
                    ObservationField(
                        name="local_value",
                        value=self._state.value,
                        scope=InformationScope.LOCAL,
                    ),
                ),
            ),
        )

    def step(self, actions: tuple[AgentAction, ...]) -> StepResult:
        self._step_count += 1
        self._state = DummyState(value=self._state.value + len(actions))

        return StepResult(
            observations=self.observations(),
            rewards={"agent-1": 0.0},
            terminated=False,
            truncated=False,
            metrics={"action_count": float(len(actions))},
        )


def accepts_environment(
    environment: DecentralizedEnvironment[DummyState],
) -> DecentralizedEnvironment[DummyState]:
    return environment


def test_dummy_environment_satisfies_protocol() -> None:
    environment = accepts_environment(DummyEnvironment())

    observations = environment.reset(seed=7)

    assert environment.state == DummyState(value=7)
    assert environment.step_count == 0
    assert observations[0].agent_id == "agent-1"


def test_environment_step_advances_deterministically() -> None:
    environment = DummyEnvironment()
    environment.reset(seed=3)

    result = environment.step(
        (
            AgentAction(
                agent_id="agent-1",
                action_type="allocate",
                amount=1.0,
            ),
        ),
    )

    assert environment.state == DummyState(value=4)
    assert environment.step_count == 1
    assert result.metrics["action_count"] == 1.0
    assert result.observations[0].step == 1