"""Deterministic scenario generation for the scheduling environment."""

from __future__ import annotations

import random
from dataclasses import dataclass

from project_a.envs.scheduling.state import Job, Machine, SchedulingState


@dataclass(frozen=True, slots=True)
class SchedulingScenarioConfig:
    """Configuration for deterministic scheduling scenarios."""

    num_jobs: int = 20
    num_machines: int = 3
    horizon_steps: int = 20
    min_duration_steps: int = 1
    max_duration_steps: int = 5
    min_cpu_required: int = 1
    max_cpu_required: int = 4
    min_machine_capacity: int = 4
    max_machine_capacity: int = 8
    min_value: float = 1.0
    max_value: float = 20.0
    deadline_slack_min: int = 1
    deadline_slack_max: int = 8
    preemptible_probability: float = 0.5

    def __post_init__(self) -> None:
        if self.num_jobs <= 0:
            raise ValueError("num_jobs must be positive")
        if self.num_machines <= 0:
            raise ValueError("num_machines must be positive")
        if self.horizon_steps <= 0:
            raise ValueError("horizon_steps must be positive")
        if self.min_duration_steps <= 0:
            raise ValueError("min_duration_steps must be positive")
        if self.max_duration_steps < self.min_duration_steps:
            raise ValueError(
                "max_duration_steps cannot be less than min_duration_steps"
            )
        if self.min_cpu_required <= 0:
            raise ValueError("min_cpu_required must be positive")
        if self.max_cpu_required < self.min_cpu_required:
            raise ValueError(
                "max_cpu_required cannot be less than min_cpu_required"
            )
        if self.min_machine_capacity <= 0:
            raise ValueError("min_machine_capacity must be positive")
        if self.max_machine_capacity < self.min_machine_capacity:
            raise ValueError(
                "max_machine_capacity cannot be less than min_machine_capacity"
            )
        if self.min_value < 0:
            raise ValueError("min_value cannot be negative")
        if self.max_value < self.min_value:
            raise ValueError("max_value cannot be less than min_value")
        if self.deadline_slack_min < 0:
            raise ValueError("deadline_slack_min cannot be negative")
        if self.deadline_slack_max < self.deadline_slack_min:
            raise ValueError(
                "deadline_slack_max cannot be less than deadline_slack_min"
            )
        if not 0.0 <= self.preemptible_probability <= 1.0:
            raise ValueError(
                "preemptible_probability must be between 0 and 1"
            )


def generate_scheduling_state(
    seed: int,
    config: SchedulingScenarioConfig | None = None,
) -> SchedulingState:
    """Generate a deterministic initial scheduling state."""

    resolved_config = config or SchedulingScenarioConfig()
    rng = random.Random(seed)

    machines = tuple(
        Machine(
            machine_id=f"machine-{index}",
            cpu_capacity=rng.randint(
                resolved_config.min_machine_capacity,
                resolved_config.max_machine_capacity,
            ),
        )
        for index in range(resolved_config.num_machines)
    )

    jobs: list[Job] = []

    for index in range(resolved_config.num_jobs):
        arrival_step = rng.randint(0, resolved_config.horizon_steps - 1)
        duration_steps = rng.randint(
            resolved_config.min_duration_steps,
            resolved_config.max_duration_steps,
        )
        cpu_required = rng.randint(
            resolved_config.min_cpu_required,
            resolved_config.max_cpu_required,
        )
        value = rng.uniform(
            resolved_config.min_value,
            resolved_config.max_value,
        )
        deadline_slack = rng.randint(
            resolved_config.deadline_slack_min,
            resolved_config.deadline_slack_max,
        )

        jobs.append(
            Job(
                job_id=f"job-{index}",
                arrival_step=arrival_step,
                duration_steps=duration_steps,
                cpu_required=cpu_required,
                value=round(value, 6),
                deadline_step=arrival_step + duration_steps + deadline_slack,
                preemptible=(
                    rng.random()
                    < resolved_config.preemptible_probability
                ),
            )
        )

    return SchedulingState(
        step=0,
        jobs=tuple(jobs),
        machines=machines,
        assignments=(),
    )