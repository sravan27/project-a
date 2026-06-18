from dataclasses import dataclass

import pytest

from project_a.core.protocol import (
    AgentAction,
    AgentObservation,
    StepResult,
)
from project_a.core.runner import run_episode


@dataclass
class DummyEnvironment:
    current_step: int = 0

    @property
    def state(self) -> object:
        return self.current_step

    @property
    def step_count(self) -> int:
        return self.current_step

    def reset(self, seed: int) -> tuple[AgentObservation, ...]:
        self.current_step = 0
        return (
            AgentObservation(
                agent_id=f"agent-{seed}",
                step=0,
                fields=(),
            ),
        )

    def observations(self) -> tuple[AgentObservation, ...]:
        return (
            AgentObservation(
                agent_id="agent",
                step=self.current_step,
                fields=(),
            ),
        )

    def step(self, actions: tuple[AgentAction, ...]) -> StepResult:
        self.current_step += 1
        terminated = self.current_step >= 2

        return StepResult(
            observations=self.observations(),
            rewards={"agent": 1.5},
            terminated=terminated,
            truncated=False,
            metrics={"step": float(self.current_step)},
        )


class NoopPolicy:
    def act(self, observation: AgentObservation) -> AgentAction:
        return AgentAction(
            agent_id=observation.agent_id,
            action_type="noop",
        )


def test_runner_accumulates_rewards() -> None:
    result = run_episode(
        DummyEnvironment(),
        NoopPolicy(),
        seed=4,
        max_steps=10,
    )

    assert result.steps == 2
    assert result.total_reward == 3.0
    assert result.terminated is True
    assert result.truncated is False
    assert result.final_metrics == {"step": 2.0}


def test_runner_is_deterministic() -> None:
    first = run_episode(
        DummyEnvironment(),
        NoopPolicy(),
        seed=7,
        max_steps=10,
    )
    second = run_episode(
        DummyEnvironment(),
        NoopPolicy(),
        seed=7,
        max_steps=10,
    )

    assert first == second


def test_runner_truncates_at_external_limit() -> None:
    result = run_episode(
        DummyEnvironment(),
        NoopPolicy(),
        seed=1,
        max_steps=1,
    )

    assert result.steps == 1
    assert result.terminated is False
    assert result.truncated is True


def test_runner_rejects_nonpositive_limit() -> None:
    with pytest.raises(ValueError, match="max_steps must be positive"):
        run_episode(
            DummyEnvironment(),
            NoopPolicy(),
            seed=1,
            max_steps=0,
        )