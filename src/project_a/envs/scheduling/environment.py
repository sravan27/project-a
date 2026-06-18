"""Deterministic scheduling environment implementation."""

from __future__ import annotations

from dataclasses import replace

from project_a.core.protocol import (
    AgentAction,
    AgentObservation,
    InformationScope,
    ObservationField,
    StepResult,
)
from project_a.envs.scheduling.actions import (
    SchedulingAction,
    SchedulingActionType,
    validate_scheduling_action,
)
from project_a.envs.scheduling.generator import (
    SchedulingScenarioConfig,
    generate_scheduling_state,
)
from project_a.envs.scheduling.state import (
    Job,
    JobStatus,
    RunningAssignment,
    SchedulingState,
)


class SchedulingEnvironment:
    """Dynamic heterogeneous job-scheduling environment."""

    def __init__(
        self,
        config: SchedulingScenarioConfig | None = None,
    ) -> None:
        self._config = config or SchedulingScenarioConfig()
        self._state = generate_scheduling_state(
            seed=0,
            config=self._config,
        )

    @property
    def state(self) -> SchedulingState:
        """Return the complete internal environment state."""
        return self._state

    @property
    def step_count(self) -> int:
        """Return the current environment step."""
        return self._state.step

    def reset(self, seed: int) -> tuple[AgentObservation, ...]:
        """Reset deterministically from a scenario seed."""
        self._state = generate_scheduling_state(
            seed=seed,
            config=self._config,
        )
        return self.observations()

    def observations(self) -> tuple[AgentObservation, ...]:
        """Return one local observation for each arrived unfinished job."""

        assignments_by_job = {
            assignment.job_id: assignment
            for assignment in self._state.assignments
        }

        observations: list[AgentObservation] = []

        for job in self._state.jobs:
            if job.arrival_step > self._state.step:
                continue

            if job.status in {
                JobStatus.COMPLETED,
                JobStatus.DROPPED,
            }:
                continue

            assignment = assignments_by_job.get(job.job_id)

            observations.append(
                AgentObservation(
                    agent_id=job.job_id,
                    step=self._state.step,
                    fields=(
                        ObservationField(
                            name="remaining_steps",
                            value=int(job.remaining_steps or 0),
                            scope=InformationScope.LOCAL,
                        ),
                        ObservationField(
                            name="cpu_required",
                            value=job.cpu_required,
                            scope=InformationScope.LOCAL,
                        ),
                        ObservationField(
                            name="deadline_step",
                            value=job.deadline_step,
                            scope=InformationScope.LOCAL,
                        ),
                        ObservationField(
                            name="value",
                            value=job.value,
                            scope=InformationScope.LOCAL,
                        ),
                        ObservationField(
                            name="is_running",
                            value=assignment is not None,
                            scope=InformationScope.LOCAL,
                        ),
                    ),
                )
            )

        return tuple(observations)

    def step(self, actions: tuple[AgentAction, ...]) -> StepResult:
        """Apply scheduling actions and advance one environment step."""

        scheduling_actions = tuple(
            self._convert_action(action)
            for action in actions
        )

        for action in scheduling_actions:
            validate_scheduling_action(self._state, action)

        state_after_actions = self._apply_actions(
            self._state,
            scheduling_actions,
        )
        next_state = self._advance_time(state_after_actions)
        self._state = next_state

        rewards = {
            job.job_id: self._reward_for_job(job)
            for job in next_state.jobs
            if job.arrival_step <= next_state.step
        }

        completed_jobs = sum(
            job.status is JobStatus.COMPLETED
            for job in next_state.jobs
        )
        dropped_jobs = sum(
            job.status is JobStatus.DROPPED
            for job in next_state.jobs
        )

        terminated = all(
            job.status in {
                JobStatus.COMPLETED,
                JobStatus.DROPPED,
            }
            for job in next_state.jobs
        )
        truncated = next_state.step >= self._config.horizon_steps

        return StepResult(
            observations=self.observations(),
            rewards=rewards,
            terminated=terminated,
            truncated=truncated,
            metrics={
                "completed_jobs": float(completed_jobs),
                "dropped_jobs": float(dropped_jobs),
                "running_jobs": float(len(next_state.assignments)),
            },
        )

    @staticmethod
    def _convert_action(action: AgentAction) -> SchedulingAction:
        try:
            action_type = SchedulingActionType(action.action_type)
        except ValueError as error:
            raise ValueError(
                f"unsupported scheduling action: {action.action_type}"
            ) from error

        machine_id = action.target_id

        if action_type is SchedulingActionType.START:
            if machine_id is None:
                raise ValueError("START action requires target_id")
        elif machine_id is not None:
            raise ValueError(
                f"{action_type.value.upper()} action cannot specify target_id"
            )

        return SchedulingAction(
            job_id=action.agent_id,
            action_type=action_type,
            machine_id=machine_id,
        )

    @staticmethod
    def _apply_actions(
        state: SchedulingState,
        actions: tuple[SchedulingAction, ...],
    ) -> SchedulingState:
        assignments = {
            assignment.job_id: assignment
            for assignment in state.assignments
        }
        jobs_by_id = {
            job.job_id: job
            for job in state.jobs
        }
        machines_by_id = {
            machine.machine_id: machine
            for machine in state.machines
        }

        for action in actions:
            if action.action_type is SchedulingActionType.NOOP:
                continue

            if action.action_type is SchedulingActionType.PREEMPT:
                assignments.pop(action.job_id)
                jobs_by_id[action.job_id] = replace(
                    jobs_by_id[action.job_id],
                    status=JobStatus.WAITING,
                )
                continue

            assert action.machine_id is not None

            job = jobs_by_id[action.job_id]
            machine = machines_by_id[action.machine_id]

            used_cpu = sum(
                assignment.cpu_allocated
                for assignment in assignments.values()
                if assignment.machine_id == machine.machine_id
            )

            if used_cpu + job.cpu_required > machine.cpu_capacity:
                raise ValueError("machine CPU capacity exceeded")

            assignments[action.job_id] = RunningAssignment(
                job_id=action.job_id,
                machine_id=machine.machine_id,
                cpu_allocated=job.cpu_required,
            )
            jobs_by_id[action.job_id] = replace(
                job,
                status=JobStatus.RUNNING,
            )

        return SchedulingState(
            step=state.step,
            jobs=tuple(
                jobs_by_id[job.job_id]
                for job in state.jobs
            ),
            machines=state.machines,
            assignments=tuple(assignments.values()),
        )

    @staticmethod
    def _advance_time(state: SchedulingState) -> SchedulingState:
        next_step = state.step + 1
        assignments_by_job = {
            assignment.job_id: assignment
            for assignment in state.assignments
        }

        next_jobs: list[Job] = []
        remaining_assignments: list[RunningAssignment] = []

        for job in state.jobs:
            assignment = assignments_by_job.get(job.job_id)

            if assignment is None:
                if (
                    job.status is JobStatus.WAITING
                    and next_step > job.deadline_step
                ):
                    next_jobs.append(
                        replace(
                            job,
                            status=JobStatus.DROPPED,
                        )
                    )
                else:
                    next_jobs.append(job)
                continue

            remaining_steps = int(job.remaining_steps or 0) - 1

            if remaining_steps <= 0:
                next_jobs.append(
                    replace(
                        job,
                        status=JobStatus.COMPLETED,
                        remaining_steps=0,
                    )
                )
            else:
                next_jobs.append(
                    replace(
                        job,
                        status=JobStatus.RUNNING,
                        remaining_steps=remaining_steps,
                    )
                )
                remaining_assignments.append(assignment)

        return SchedulingState(
            step=next_step,
            jobs=tuple(next_jobs),
            machines=state.machines,
            assignments=tuple(remaining_assignments),
        )

    @staticmethod
    def _reward_for_job(job: Job) -> float:
        if job.status is JobStatus.COMPLETED:
            return job.value

        if job.status is JobStatus.DROPPED:
            return -job.value

        return 0.0