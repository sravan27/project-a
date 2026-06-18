"""Shared typed protocol for decentralized coordination environments."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, TypeAlias


Scalar: TypeAlias = int | float | bool | str


class InformationScope(StrEnum):
    """Where an observation field originated."""

    LOCAL = "local"
    NEIGHBOUR = "neighbour"
    DELAYED = "delayed"
    ESTIMATED = "estimated"
    PRIVILEGED = "privileged"


@dataclass(frozen=True, slots=True)
class ObservationField:
    """One named value exposed to an agent."""

    name: str
    value: Scalar
    scope: InformationScope
    age_steps: int = 0

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Observation field name cannot be empty")
        if self.age_steps < 0:
            raise ValueError("age_steps cannot be negative")


@dataclass(frozen=True, slots=True)
class AgentObservation:
    """Information available to one agent at one environment step."""

    agent_id: str
    step: int
    fields: tuple[ObservationField, ...]

    def __post_init__(self) -> None:
        if not self.agent_id.strip():
            raise ValueError("agent_id cannot be empty")
        if self.step < 0:
            raise ValueError("step cannot be negative")

        names = [field.name for field in self.fields]
        if len(names) != len(set(names)):
            raise ValueError("Observation field names must be unique")

    def contains_privileged_information(self) -> bool:
        """Return whether this observation exposes globally privileged state."""
        return any(
            field.scope is InformationScope.PRIVILEGED
            for field in self.fields
        )

@dataclass(frozen=True, slots=True)
class AgentAction:
    """An action proposed by a decentralized policy."""

    agent_id: str
    action_type: str
    amount: float = 0.0
    target_id: str | None = None

    def __post_init__(self) -> None:
        if not self.agent_id.strip():
            raise ValueError("agent_id cannot be empty")
        if not self.action_type.strip():
            raise ValueError("action_type cannot be empty")
        if self.target_id is not None and not self.target_id.strip():
            raise ValueError("target_id cannot be blank")


@dataclass(frozen=True, slots=True)
class StepResult:
    """Result returned after an environment applies agent actions."""

    observations: tuple[AgentObservation, ...]
    rewards: dict[str, float]
    terminated: bool
    truncated: bool
    metrics: dict[str, float]


class DecentralizedPolicy(Protocol):
    """Interface implemented by all decentralized baseline policies."""

    def act(self, observation: AgentObservation) -> AgentAction:
        """Return an action using only the supplied observation."""
        ...