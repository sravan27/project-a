"""Deterministic benchmark episode runner."""

from __future__ import annotations

from dataclasses import dataclass

from project_a.core.environment import DecentralizedEnvironment
from project_a.core.protocol import DecentralizedPolicy


@dataclass(frozen=True, slots=True)
class EpisodeResult:
    """Summary of one completed benchmark episode."""

    seed: int
    steps: int
    total_reward: float
    terminated: bool
    truncated: bool
    final_metrics: dict[str, float]


def run_episode(
    environment: DecentralizedEnvironment[object],
    policy: DecentralizedPolicy,
    *,
    seed: int,
    max_steps: int,
) -> EpisodeResult:
    """Run one deterministic episode using a shared policy."""

    if max_steps <= 0:
        raise ValueError("max_steps must be positive")

    observations = environment.reset(seed)
    total_reward = 0.0
    final_metrics: dict[str, float] = {}
    terminated = False
    truncated = False
    steps = 0

    while steps < max_steps:
        actions = tuple(
            policy.act(observation)
            for observation in observations
        )

        result = environment.step(actions)
        total_reward += sum(result.rewards.values())
        final_metrics = dict(result.metrics)
        terminated = result.terminated
        truncated = result.truncated
        steps += 1

        if terminated or truncated:
            break

        observations = result.observations

    if steps >= max_steps and not terminated:
        truncated = True

    return EpisodeResult(
        seed=seed,
        steps=steps,
        total_reward=total_reward,
        terminated=terminated,
        truncated=truncated,
        final_metrics=final_metrics,
    )