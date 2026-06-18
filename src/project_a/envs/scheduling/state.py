"""Immutable state models for the scheduling environment."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class JobStatus(StrEnum):
    """Lifecycle state of a scheduling job."""

    WAITING = "waiting"
    RUNNING = "running"
    COMPLETED = "completed"
    DROPPED = "dropped"


@dataclass(frozen=True, slots=True)
class Job:
    """One schedulable job competing for compute resources."""

    job_id: str
    arrival_step: int
    duration_steps: int
    cpu_required: int
    value: float
    deadline_step: int
    preemptible: bool
    status: JobStatus = JobStatus.WAITING
    remaining_steps: int | None = None

    def __post_init__(self) -> None:
        if not self.job_id.strip():
            raise ValueError("job_id cannot be empty")
        if self.arrival_step < 0:
            raise ValueError("arrival_step cannot be negative")
        if self.duration_steps <= 0:
            raise ValueError("duration_steps must be positive")
        if self.cpu_required <= 0:
            raise ValueError("cpu_required must be positive")
        if self.value < 0:
            raise ValueError("value cannot be negative")
        if self.deadline_step < self.arrival_step:
            raise ValueError("deadline_step cannot precede arrival_step")

        remaining = self.duration_steps if self.remaining_steps is None else self.remaining_steps
        if remaining < 0:
            raise ValueError("remaining_steps cannot be negative")
        if remaining > self.duration_steps:
            raise ValueError("remaining_steps cannot exceed duration_steps")

        object.__setattr__(self, "remaining_steps", remaining)


@dataclass(frozen=True, slots=True)
class Machine:
    """One heterogeneous compute machine."""

    machine_id: str
    cpu_capacity: int

    def __post_init__(self) -> None:
        if not self.machine_id.strip():
            raise ValueError("machine_id cannot be empty")
        if self.cpu_capacity <= 0:
            raise ValueError("cpu_capacity must be positive")


@dataclass(frozen=True, slots=True)
class RunningAssignment:
    """A job currently assigned to a machine."""

    job_id: str
    machine_id: str
    cpu_allocated: int

    def __post_init__(self) -> None:
        if not self.job_id.strip():
            raise ValueError("job_id cannot be empty")
        if not self.machine_id.strip():
            raise ValueError("machine_id cannot be empty")
        if self.cpu_allocated <= 0:
            raise ValueError("cpu_allocated must be positive")


@dataclass(frozen=True, slots=True)
class SchedulingState:
    """Complete internal state of the scheduling environment."""

    step: int
    jobs: tuple[Job, ...]
    machines: tuple[Machine, ...]
    assignments: tuple[RunningAssignment, ...]

    def __post_init__(self) -> None:
        if self.step < 0:
            raise ValueError("step cannot be negative")

        job_ids = [job.job_id for job in self.jobs]
        if len(job_ids) != len(set(job_ids)):
            raise ValueError("job_id values must be unique")

        machine_ids = [machine.machine_id for machine in self.machines]
        if len(machine_ids) != len(set(machine_ids)):
            raise ValueError("machine_id values must be unique")

        known_jobs = set(job_ids)
        known_machines = set(machine_ids)

        for assignment in self.assignments:
            if assignment.job_id not in known_jobs:
                raise ValueError("assignment references unknown job")
            if assignment.machine_id not in known_machines:
                raise ValueError("assignment references unknown machine")

        assigned_jobs = [assignment.job_id for assignment in self.assignments]
        if len(assigned_jobs) != len(set(assigned_jobs)):
            raise ValueError("a job cannot be assigned more than once")

        cpu_by_machine: dict[str, int] = {}
        for assignment in self.assignments:
            cpu_by_machine[assignment.machine_id] = (
                cpu_by_machine.get(assignment.machine_id, 0)
                + assignment.cpu_allocated
            )

        capacity_by_machine = {
            machine.machine_id: machine.cpu_capacity
            for machine in self.machines
        }

        for machine_id, allocated_cpu in cpu_by_machine.items():
            if allocated_cpu > capacity_by_machine[machine_id]:
                raise ValueError("machine CPU capacity exceeded")