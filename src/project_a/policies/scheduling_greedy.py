"""Deterministic greedy baseline for scheduling."""

from __future__ import annotations

from project_a.core.protocol import AgentAction, AgentObservation


def _field_value(
    observation: AgentObservation,
    name: str,
) -> int | float | bool | str:
    for field in observation.fields:
        if field.name == name:
            return field.value

    raise ValueError(f"observation is missing required field: {name}")


class GreedySchedulingPolicy:
    """Start waiting jobs on one fixed machine; noop when running."""

    def __init__(self, machine_id: str) -> None:
        if not machine_id.strip():
            raise ValueError("machine_id cannot be empty")

        self._machine_id = machine_id

    def act(self, observation: AgentObservation) -> AgentAction:
        is_running = _field_value(observation, "is_running")

        if not isinstance(is_running, bool):
            raise TypeError("is_running must be a bool")

        if is_running:
            return AgentAction(
                agent_id=observation.agent_id,
                action_type="noop",
            )

        return AgentAction(
            agent_id=observation.agent_id,
            action_type="start",
            target_id=self._machine_id,
        )