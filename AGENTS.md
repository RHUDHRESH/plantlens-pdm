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
