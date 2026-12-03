"""The pilot's target: every stage at 0.10. Not a study arm; used to measure throughput and
check that Prove stores and Trace reads what the policy emits."""

from trace_launch_study.policy import make_target

pilot = make_target({"review": 0.10, "sample": 0.10, "measure": 0.10})
