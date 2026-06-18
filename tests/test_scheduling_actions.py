import pytest

from project_a.envs.scheduling.actions import (
    SchedulingAction,
    SchedulingActionType,
    validate_scheduling_action,
)
from project_a.envs.scheduling.state import (
    Job,
    Machine,
    RunningAssignment,
    SchedulingState,
)


def make_job(
    *,
    job_id: str = "job-1",
    arrival_step: int = 0,
    preemptible: bool = True,
) -> Job:
    return Job(
        job_id=job_id,
        arrival_step=arrival_step,
        duration_steps=4,
        cpu_required=2,
        value=10.0,
        deadline_step=8,
        preemptible=preemptible,
    )


def make_state(
    *,
    step: int = 0,
    jobs: tuple[Job, ...] | None = None,
    assignments: tuple[RunningAssignment, ...] = (),
) -> SchedulingState:
    return SchedulingState(
        step=step,
        jobs=jobs or (make_job(),),
        machines=(Machine(machine_id="machine-1", cpu_capacity=4),),
        assignments=assignments,
    )


def test_start_requires_machine_id() -> None:
    with pytest.raises(
        ValueError,
        match="START action requires machine_id",
    ):
        SchedulingAction(
            job_id="job-1",
            action_type=SchedulingActionType.START,
        )


def test_start_rejects_unknown_machine() -> None:
    state = make_state()
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.START,
        machine_id="missing-machine",
    )

    with pytest.raises(
        ValueError,
        match="START action references unknown machine",
    ):
        validate_scheduling_action(state, action)


def test_start_rejects_job_that_has_not_arrived() -> None:
    state = make_state(
        step=2,
        jobs=(make_job(arrival_step=3),),
    )
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.START,
        machine_id="machine-1",
    )

    with pytest.raises(
        ValueError,
        match="job has not arrived yet",
    ):
        validate_scheduling_action(state, action)


def test_start_rejects_already_assigned_job() -> None:
    state = make_state(
        assignments=(
            RunningAssignment(
                job_id="job-1",
                machine_id="machine-1",
                cpu_allocated=2,
            ),
        ),
    )
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.START,
        machine_id="machine-1",
    )

    with pytest.raises(ValueError, match="job is already assigned"):
        validate_scheduling_action(state, action)


def test_preempt_rejects_unassigned_job() -> None:
    state = make_state()
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.PREEMPT,
    )

    with pytest.raises(
        ValueError,
        match="cannot preempt an unassigned job",
    ):
        validate_scheduling_action(state, action)


def test_preempt_rejects_non_preemptible_job() -> None:
    job = make_job(preemptible=False)
    state = make_state(
        jobs=(job,),
        assignments=(
            RunningAssignment(
                job_id="job-1",
                machine_id="machine-1",
                cpu_allocated=2,
            ),
        ),
    )
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.PREEMPT,
    )

    with pytest.raises(ValueError, match="job is not preemptible"):
        validate_scheduling_action(state, action)


def test_valid_start_action_passes_validation() -> None:
    state = make_state()
    action = SchedulingAction(
        job_id="job-1",
        action_type=SchedulingActionType.START,
        machine_id="machine-1",
    )

    validate_scheduling_action(state, action)