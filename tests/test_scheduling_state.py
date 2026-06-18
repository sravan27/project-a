import pytest

from project_a.envs.scheduling.state import (
    Job,
    JobStatus,
    Machine,
    RunningAssignment,
    SchedulingState,
)


def make_job(job_id: str = "job-1") -> Job:
    return Job(
        job_id=job_id,
        arrival_step=0,
        duration_steps=4,
        cpu_required=2,
        value=10.0,
        deadline_step=8,
        preemptible=True,
    )


def test_job_defaults_remaining_steps_to_duration() -> None:
    job = make_job()

    assert job.remaining_steps == 4
    assert job.status is JobStatus.WAITING


def test_job_rejects_deadline_before_arrival() -> None:
    with pytest.raises(
        ValueError,
        match="deadline_step cannot precede arrival_step",
    ):
        Job(
            job_id="job-1",
            arrival_step=5,
            duration_steps=2,
            cpu_required=1,
            value=1.0,
            deadline_step=4,
            preemptible=False,
        )


def test_state_rejects_duplicate_job_ids() -> None:
    with pytest.raises(ValueError, match="job_id values must be unique"):
        SchedulingState(
            step=0,
            jobs=(make_job("job-1"), make_job("job-1")),
            machines=(Machine(machine_id="machine-1", cpu_capacity=4),),
            assignments=(),
        )


def test_state_rejects_unknown_assignment_job() -> None:
    with pytest.raises(ValueError, match="assignment references unknown job"):
        SchedulingState(
            step=0,
            jobs=(make_job("job-1"),),
            machines=(Machine(machine_id="machine-1", cpu_capacity=4),),
            assignments=(
                RunningAssignment(
                    job_id="missing-job",
                    machine_id="machine-1",
                    cpu_allocated=1,
                ),
            ),
        )


def test_state_rejects_duplicate_job_assignment() -> None:
    with pytest.raises(
        ValueError,
        match="a job cannot be assigned more than once",
    ):
        SchedulingState(
            step=0,
            jobs=(make_job("job-1"),),
            machines=(
                Machine(machine_id="machine-1", cpu_capacity=4),
                Machine(machine_id="machine-2", cpu_capacity=4),
            ),
            assignments=(
                RunningAssignment(
                    job_id="job-1",
                    machine_id="machine-1",
                    cpu_allocated=1,
                ),
                RunningAssignment(
                    job_id="job-1",
                    machine_id="machine-2",
                    cpu_allocated=1,
                ),
            ),
        )


def test_state_rejects_machine_capacity_violation() -> None:
    with pytest.raises(ValueError, match="machine CPU capacity exceeded"):
        SchedulingState(
            step=0,
            jobs=(make_job("job-1"), make_job("job-2")),
            machines=(Machine(machine_id="machine-1", cpu_capacity=2),),
            assignments=(
                RunningAssignment(
                    job_id="job-1",
                    machine_id="machine-1",
                    cpu_allocated=2,
                ),
                RunningAssignment(
                    job_id="job-2",
                    machine_id="machine-1",
                    cpu_allocated=1,
                ),
            ),
        )