# PlantLens PdM | motor monitoring starter

[Agent instructions](AGENTS.md) · [Equations and worked example](MATH.md) · [Executable math checks](test_math.py)

Run `python pdm.py` for synthetic JSON output and `python -m unittest -v` for checks.
Python 3.10+ with no external dependencies. This independent prototype has no ABB code or field validation.

Import `assess(healthy, recent)` from pdm.py. Pass two chronological lists of dictionaries using demo() as the schema. Use one motor at steady speed with load within a five percentage point range. Each consecutive hour supply temperature in °C, vibration velocity RMS in mm/s and current RMS in A. Use at least 20 verified healthy hours followed by at least five evaluation hours. Keep the baseline frozen. Split different assets and operating regimes upstream. Unknown means insufficient or incompatible input. Never convert it to healthy.

Each signal uses a median and scaled median absolute deviation with a noise floor. Three successive readings at least three robust deviations above baseline trigger review. For strictly increasing five-hour windows the fitted slope projects time to a six-deviation review threshold up to five hours ahead. The demo gives 0.71 hours for vibration. This estimates a statistical threshold crossing only. Remaining life stays null. Recommendations are hypotheses for human review.

Before deployment calibrate floors, thresholds and window length by asset type. Replay unseen chronological logs against maintenance records. Measure false alerts per asset-month, missed events and lead time. Log operator findings and keep this module separate from machine controls.
