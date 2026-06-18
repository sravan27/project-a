"""Typed interface shared by all Project A environments."""

from __future__ import annotations

from typing import Protocol, TypeVar

from project_a.core.protocol import AgentAction, AgentObservation, StepResult

StateT_co = TypeVar("StateT_co", covariant=True)


class DecentralizedEnvironment(Protocol[StateT_co]):   
    @property
    def state(self) -> StateT_co:
        """Return the current internal environment state."""
        ...

    @property
    def step_count(self) -> int:
        """Return the current environment step."""
        ...

    def reset(self, seed: int) -> tuple[AgentObservation, ...]:
        """Reset deterministically and return initial agent observations."""
        ...

    def observations(self) -> tuple[AgentObservation, ...]:
        """Return observations available at the current step."""
        ...

    def step(self, actions: tuple[AgentAction, ...]) -> StepResult:
        """Apply one action per agent and advance the environment."""
        ...