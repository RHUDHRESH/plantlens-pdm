# Synthetic stress test

Regenerate with `python replay.py > RESULTS.md`. Read [the protocol](VALIDATION.md) before interpreting counts.

40 runs per row × 25 post-change hourly decisions. Delay is hours from onset among runs with a review. Forecasts count hours with any numeric projection.

| Case | Runs with review | Median delay (h) | Review hours | Unknown hours | Forecast hours |
|---|---:|---:|---:|---:|---:|
| healthy | 0 | — | 0 | 0 | 0 |
| spike | 0 | — | 0 | 0 | 0 |
| drift | 40 | 9.0 | 638 | 0 | 124 |
| slow | 0 | — | 0 | 0 | 0 |
| drop | 0 | — | 0 | 0 | 0 |
| bias | 40 | 2.0 | 920 | 0 | 10 |
| hot_room | 40 | 2.0 | 920 | 0 | 10 |
| load_shift | 0 | — | 0 | 1000 | 0 |
| missing | 0 | — | 0 | 800 | 0 |
| flat_sensor | 0 | — | 0 | 0 | 0 |
| contamination | 0 | — | 0 | 0 | 0 |
| noisy | 14 | 21.0 | 42 | 0 | 1 |
| recovery | 40 | 2.0 | 320 | 0 | 8 |
| quantized | 0 | — | 0 | 0 | 0 |

## Experimental detector (no forecast output)

| Case | Runs with review | Median delay (h) | Review hours | Unknown hours | Forecast hours |
|---|---:|---:|---:|---:|---:|
| healthy | 0 | — | 0 | 0 | 0 |
| spike | 0 | — | 0 | 0 | 0 |
| drift | 40 | 7.0 | 737 | 0 | 0 |
| slow | 40 | 17.0 | 326 | 0 | 0 |
| drop | 40 | 3.0 | 880 | 0 | 0 |
| bias | 40 | 3.0 | 880 | 0 | 0 |
| hot_room | 40 | 3.0 | 880 | 0 | 0 |
| load_shift | 0 | — | 0 | 1000 | 0 |
| missing | 40 | 10.0 | 600 | 200 | 0 |
| flat_sensor | 0 | — | 0 | 840 | 0 |
| contamination | 0 | — | 0 | 1000 | 0 |
| noisy | 29 | 14 | 347 | 275 | 0 |
| recovery | 40 | 3.0 | 880 | 0 | 0 |
| quantized | 0 | — | 0 | 1000 | 0 |
