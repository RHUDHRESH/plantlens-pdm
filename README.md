# PlantLens PdM | motor monitoring

Read-only Python prototype for a single motor at a comparable operating point. It flags sustained departures from a healthy reference and sometimes projects the next statistical threshold. It has no field validation, verified failure labels or ABB source code.

## Start here

Python 3.10+ with the standard library. Run from the repository root.

```sh
python pdm.py
python -m unittest -v
python replay.py
```

The demo should return review for vibration, a score of 5.25, 0.71 hours to the next review threshold and null remaining life. The replay prints two Markdown tables. The tests compare regenerated results against the committed report.

| Question | Read | Execute |
|---|---|---|
| How does each input become a decision? | [Baseline math and numerical trace](MATH.md) | [pdm.py](pdm.py) |
| What should a coding agent do first? | [Agent instructions](AGENTS.md) | [Arithmetic tests](test_math.py) |
| Why try a second detector? | [Derivations and proposed extensions](THEORY.md) | [Experimental CUSUM](shadow.py) |
| What fails under stress? | [Results](RESULTS.md) | [Paired replay](replay.py) |
| How should this be evaluated on actual machines? | [Validation protocol](VALIDATION.md) | [Replay tests](test_replay.py) |

## Decision

Keep pdm.assess as the reference. Keep shadow.assess_shadow experimental. On 40 synthetic slow ramps the experimental detector raised 40 reviews and the reference raised zero. On rounded temperatures the experiment abstained on every evaluated hour. It also kept reviewing throughout all 15 recovered hours per run. Neither method distinguishes sensor bias from a physical change.

## Integrate

```python
from pdm import assess, demo
rows = demo()
decision = assess(rows[:20], rows[20:])
print(decision['status'], decision.get('alerts'), decision['rul_hours'])
```

Supply separate verified healthy and recent lists. Each row needs asset, hour, load_pct, temp_c, vibration_mm_s and current_a. Validate units and time order upstream. Unknown means the monitor cannot assess this input. Never infer remaining life or a confirmed diagnosis from the result.
