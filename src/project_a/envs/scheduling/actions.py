"""Scheduling-specific action vocabulary and validation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from project_a.envs.scheduling.state import SchedulingState


class SchedulingActionType(StrEnum):
    """Supported scheduling actions."""

    START = "start"
    PREEMPT = "preempt"
    NOOP = "noop"


@dataclass(frozen=True, slots=True)
class SchedulingAction:
    """Action proposed for one job in the scheduling environment."""

    job_id: str
    action_type: SchedulingActionType
    machine_id: str | None = None

    def __post_init__(self) -> None:
        if not self.job_id.strip():
            raise ValueError("job_id cannot be empty")

        if self.action_type is SchedulingActionType.START:
            if self.machine_id is None or not self.machine_id.strip():
                raise ValueError("START action requires machine_id")

        if self.action_type is SchedulingActionType.PREEMPT:
            if self.machine_id is not None:
                raise ValueError("PREEMPT action cannot specify machine_id")

        if self.action_type is SchedulingActionType.NOOP:
            if self.machine_id is not None:
                raise ValueError("NOOP action cannot specify machine_id")


def validate_scheduling_action(
    state: SchedulingState,
    action: SchedulingAction,
) -> None:
    """Raise ValueError if an action is invalid for the current state."""

    jobs_by_id = {job.job_id: job for job in state.jobs}
    machines_by_id = {
        machine.machine_id: machine
        for machine in state.machines
    }
    assignments_by_job = {
        assignment.job_id: assignment
        for assignment in state.assignments
    }

    if action.job_id not in jobs_by_id:
        raise ValueError("action references unknown job")

    if (
        action.action_type is SchedulingActionType.START
        and action.machine_id not in machines_by_id
    ):
        raise ValueError("START action references unknown machine")

    if action.action_type is SchedulingActionType.START:
        if action.job_id in assignments_by_job:
            raise ValueError("job is already assigned")

        job = jobs_by_id[action.job_id]
        if job.arrival_step > state.step:
            raise ValueError("job has not arrived yet")

    if action.action_type is SchedulingActionType.PREEMPT:
        if action.job_id not in assignments_by_job:
            raise ValueError("cannot preempt an unassigned job")

        job = jobs_by_id[action.job_id]
        if not job.preemptible:
            raise ValueError("job is not preemptible")