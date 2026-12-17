# Working on PlantLens PdM

Read MATH.md, then trace demo() through assess() in pdm.py. Run these commands from the repository root with Python 3.10+.

    python pdm.py
    python -m unittest -v

Use the standard library. The monitor is read-only. Keep equipment control outside this package.

## Integration contract

Call assess(healthy, recent) separately per asset and operating regime. See MATH.md for fields and units. Validate incoming types before calling. Do not interpolate missing hours or silently update the healthy baseline.

- unknown returns only status and rul_hours. Request better data and skip evidence rendering.
- monitor and review include asset, alerts, evidence, action and rul_hours. Each evidence entry includes baseline, observed, z and hours_to_6z. Use alerts directly because rounded scores can hide a threshold boundary.
- Report all flagged channels with units. Present action as a suggestion. Never invent a confirmed fault, confidence percentage, health score or remaining life. Preserve nulls.

## Changing the model

Add a failing test for the intended change first. Keep the formula, implementation and tests in sync. Separate proposed features from implemented behavior. Before changing defaults for field use, replay held-out assets chronologically with healthy-only calibration. Track false alerts per asset-month, missed maintenance events and warning lead time. Record the event definition, matching window and repeated-alert grouping rule. Synthetic tests establish code behavior only.

## Handoff for coding agents

Read [THEORY.md](THEORY.md) for derivations, [VALIDATION.md](VALIDATION.md) for the protocol and [RESULTS.md](RESULTS.md) for observed behavior. Never change the expected report just to pass tests. Run `python -m unittest -v` on the unchanged checkout first.

| Task | Entry point | Evidence required before merging |
|---|---|---|
| Understand the default decision | pdm.assess, test_math.py | Reproduce 0.71 hours and explain each null case. |
| Audit a scenario | replay.fixture, replay.replay, replay.summarize | Report seed, onset, first differing hour, channel values and status. |
| Improve data quality | shadow.valid, assess_shadow | Keep a rounded but functioning channel distinct from a stuck sensor. Demonstrate behavior with a simultaneous change on another channel. |
| Improve recovery | shadow.assess_shadow | Report delay, missed changes, repeat episodes and review hours after recovery together. |
| Integrate telemetry | Add an adapter outside pdm.py | Test duplicate and out-of-order timestamps, UTC conversion, units, sensor identity, restart, stale data and calibration boundaries. |
| Propose field deployment | VALIDATION.md | Supply independent event labels, coverage, false episode budget and held-out results. |

### Inspect one failing case

Run the following in a Python shell from this directory.

```python
from replay import fixture, replay
from shadow import assess_shadow
rows = fixture('recovery', 0)
base = dict(replay(rows))
candidate = dict(replay(rows, assess_shadow))
for hour in (35, 36, 38, 39, 45, 46, 60):
    print(hour, base[hour]['status'], candidate[hour]['status'],
          candidate[hour]['evidence']['vibration_mm_s']['up'])
```

At hour 46 the input has recovered. Trace the accumulator before proposing a reset. A blind reset on every review would hide sustained changes. Evaluate separate incident state and recovery confirmation. Add counterexamples with a brief recovery followed by relapse.

### Boundaries

The default and experimental outputs differ. The experimental path omits action and threshold ETA, adds up/down evidence and may supply a reason for unknown. Never route its output into the default renderer without an explicit adapter. Preserve both raw decisions and algorithm version. Do not trigger equipment actions or auto-open work orders from this simulation.

Synthetic data and parameters were chosen during development. Keep a separate unseen evaluation set for any performance claim. Do not import customer telemetry into version control. Document model changes with the hypothesis, test fixture, observed tradeoff, affected channels and rollback path.
