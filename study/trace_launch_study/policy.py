"""The study's scripted policy: Tasks' depth:d3 chain, one sampled call per step, each step
failing independently at a per-stage rate, and one span per sampled call so that Trace can
place the run on its step clock.

What is Tasks' and what is the study's, exactly:

* Tasks' (imported, read only, Poisson Tasks main at the commit the pre-registration pins):
  the task generator (``generate``), the scenario and engine (``scenario_for``, ``init_state``,
  ``apply``), the ``Run`` record, the outcome map (``to_episode``, which judges ``passed`` or
  ``wrong_state`` under the strict label), the cfg contract (``_check_cfg``,
  ``_check_generator_hash``), the corrupted call (``_botch``), the closing reply (``_REPLY``)
  and the scripted format spec (``_DIRECT``). The five underscored names are the adapter's
  own scripted-path pieces; they are imported rather than copied so that the study runs the
  adapter's rule and not a paraphrase of it.
* The study's: which call fails. Tasks' ``faulty`` policy fails every required call at one
  rate keyed on the task seed alone, so the same task always fails the same way. This policy
  fails each call at the rate of its *stage* (``review``, ``sample``, ``measure``: the three
  calls of every depth:d3 chain, in that order), keyed on the seed Prove derives per run, so
  the same task re-run under a fresh salt draws afresh. That is the one property a re-run
  study needs and a deterministic policy cannot give.
* The trace: one ``tool`` span per sampled call, ``step_name`` the stage, in call order. The
  closing reply is Tasks' scripted ``Done.`` turn and is not a step. A run that fails at step
  k has k spans, the k-th carrying the engine's rejection as ``error``.

A target is ``(cfg, seed) -> proofload.Episode``. ``cfg["task"]`` is the task seed (the cell);
``seed`` is Prove's per-episode seed (the agent's randomness).
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Mapping
from typing import Any

from poisson_tasks.adapter import _DIRECT, _REPLY, Run, _botch, _check_cfg, _check_generator_hash
from poisson_tasks.adapter import to_episode
from poisson_tasks.engine import apply, init_state
from poisson_tasks.knobs import ArmSpec
from poisson_tasks.tasks import Turn, generate, scenario_for
from proofload import Episode
from proofload.trace import Span, Trace

ARM = ArmSpec(
    knob="depth", level=3, control=None, strictness="strict", split="eval",
    generator_version="tg-m3-v1",
)
SLACK = 4
HORIZON = 8
STAGES: tuple[str, ...] = ("review", "sample", "measure")
SOURCE_VERSION = "trace-launch-study/1"
_DRAW_DOMAIN = b"trace-launch-study/draw/1\n"


def draw(seed: int, stage: str, step: int) -> float:
    """A uniform number in [0, 1) from a keyed hash of Prove's seed, the stage and the step:
    the same in every process and under every PYTHONHASHSEED. 53 bits, so 1.0 is unreachable."""
    material = _DRAW_DOMAIN + f"{seed}\x1f{stage}\x1f{step}".encode("ascii")
    return (int.from_bytes(hashlib.sha256(material).digest()[:8], "big") >> 11) / (1 << 53)


def stage_of(tool_name: str) -> str:
    """``submit_review_contract`` -> ``review``. Refuses a name outside the three stages."""
    parts = tool_name.split("_")
    if len(parts) < 3 or parts[0] != "submit" or parts[1] not in STAGES:
        raise ValueError(f"tool {tool_name!r} is not a submit_<stage>_<domain> call")
    return parts[1]


def check_rates(rates: Mapping[str, Any]) -> dict[str, float]:
    if set(rates) != set(STAGES):
        raise ValueError(f"rates must name exactly {STAGES}, got {sorted(rates)}")
    out: dict[str, float] = {}
    for stage in STAGES:
        value = rates[stage]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
            raise ValueError(f"rate for {stage!r} must be a number in [0, 1], got {value!r}")
        out[stage] = float(value)
    return out


def make_target(rates: Mapping[str, Any]):
    """The target for one version: the per-stage failure rates, fixed."""
    fixed = check_rates(rates)

    def target(cfg: Mapping[str, Any], seed: int) -> Episode:
        _check_cfg(cfg, ARM, SLACK, HORIZON)
        task = cfg.get("task")
        if isinstance(task, float) and task.is_integer():
            task = int(task)
        if isinstance(task, bool) or not isinstance(task, int):
            raise ValueError(f"cfg['task'] must be an integer task seed, got {task!r}")
        bundle = generate(ARM, task)
        _check_generator_hash(cfg, bundle)
        record = bundle.goal[1]
        state = init_state(scenario_for(bundle.seed, bundle.split), bundle.seq_start)
        turns: list[Turn] = []
        messages: list[str] = []
        spans: list[Span] = []
        for step, call in enumerate(bundle.reference_calls):
            stage = stage_of(call[0])
            failed = draw(seed, stage, step) < fixed[stage]
            made = _botch(call, record) if failed else call
            start = time.time_ns()
            state, observation = apply(state, made)
            end = max(time.time_ns(), start)
            turns.append(Turn(content="", calls=(made,), finish_reason="tool_calls"))
            messages.append(observation)
            spans.append(
                Span(
                    span_id=f"s{step + 1}", parent_id=None, kind="tool", name=call[0],
                    start_ns=start, end_ns=end, step_name=stage,
                    error=observation if failed else None,
                )
            )
            if failed:
                break
        run = Run(
            turns=(*turns, _REPLY), tool_messages=tuple(messages), ended_with_reply=True,
            turn_limit_hit=False, fmt=_DIRECT,
        )
        trace = Trace(spans=tuple(spans), source="record", source_version=SOURCE_VERSION)
        return to_episode(
            ARM, bundle, run, slack=SLACK, horizon=HORIZON,
            meta={"policy": "trace-launch-study", "stages": list(STAGES), "trace": trace.to_dict()},
        )

    return target
