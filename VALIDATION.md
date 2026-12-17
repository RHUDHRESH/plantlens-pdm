# What the experiment establishes

Run `python -m unittest -v` before regenerating anything. The suite compares the saved [results](RESULTS.md) to a fresh replay. Replacing the expected file first would hide a regression. For a candidate change run `python replay.py > candidate.md` and compare with `git diff --no-index RESULTS.md candidate.md`. Review the changed rows and causal explanation before accepting a new reference.

## Protocol

[replay.py](replay.py) builds 14 scenarios × 40 seeds. Each of the two detectors sees the same 560 histories. One row represents one hour. At hour h the detector sees reference hours 0–23 and observations 24 through h. The replay first emits at hour 28. The reported evaluation interval is hours 36–60 inclusive, giving 14,000 decisions per detector. It excludes warm-up and pre-change decisions. Missing hour 41 counts as unknown at the adapter. Labels and future readings are never passed to the detector.

Baseline signals are independent bounded uniform perturbations around vibration 1 ± 0.035 mm/s, temperature 50 ± 0.4 °C and current 8 ± 0.08 A. Load is 70%. The extra noisy draw changes the random stream in that case. These deliberately simple distributions omit autocorrelation, changing speed, seasonal variation and fleet differences. Forty seeds are repetitions of one generator. They are not 40 machines.

| Scenario | Intervention from hour 36 unless stated | What to inspect |
|---|---|---|
| healthy | None | Noise is smaller than the floors by design. Zero reviews say little about a real plant. |
| spike | Add 0.8 mm/s once | An impulse alone should not drive a review. |
| drift | Add 0.04 mm/s for each elapsed sample including the first | Compare first review and forecast availability. |
| slow | Add 0.01 mm/s per sample | Final shift is only 0.25 mm/s. The reference threshold is unreachable under this bounded noise. |
| drop | Subtract 2 A | Negative changes are invisible to the original high-side test. |
| bias | Add 0.5 mm/s to the measurement | A calibration step can look like a mechanical change. |
| hot_room | Add 5 °C | Ambient temperature is absent from the inputs. The label is an experimental assumption. |
| load_shift | Drift plus load moving to 85% | Both methods abstain outside the reference regime. |
| missing | Drift with hour 41 removed | Compare the cost of rejecting a full prefix with starting a fresh segment. |
| flat_sensor | Freeze vibration at 1 mm/s | Check for silent failure of a channel. |
| contamination | Drift with 0.05 × hour added only in the reference | The estimate of normal is compromised. |
| noisy | Drift plus independent uniform ±0.45 mm/s noise throughout | Compare delay together with abstention. |
| recovery | Add 0.5 mm/s for hours 36–45 only | Measure continued reviews after the shift ends. |
| quantized | Round all temperature samples to integer °C | Correct readings can repeat exactly. |

## Read the results without inflating performance

Runs with review count histories with at least one review. A sustained alert counts once here and many times in review hours. Median delay excludes runs with no review. Compare detection count first. In the noisy case, the experimental detector abstained for 275 hours, equivalent to 11 entire runs because of its reference check. Its 14-hour median describes the 29 reviewed runs only.

The missing case yields 800 unknown hours for the original monitor because a single discontinuity remains in every subsequent prefix. The experimental rule needs five valid samples after the gap, giving 200 unknown hours. This result depends on replay retaining the full prefix. Feed an adapter that silently renumbers hours and both results become misleading.

In recovery the original produces eight review hours per run, ending at hour 45. The experimental detector produces 22 per run, including every one of the 15 recovered hours. The accumulation remembers old evidence too long. In quantized data it suppresses every decision. Keep it isolated until both behaviors are addressed.

Forecast hours measure availability only. No simulator row is a verified equipment failure. No result here estimates real-world precision, remaining life, cost savings or effectiveness against bearing faults.

## Field evaluation plan

1. Freeze an asset registry, units, sensor placement, sampling method, regime boundaries, timezone, model revision and calibration interval. Store raw event time and receipt time. At replay time use only records already received. Log missingness separately from intentional downtime.
2. Collect independent work orders with asset, component, failure mode, first confirmed symptom, functional failure time if known, intervention interval, findings and outcome. Track unresolved events. Separate preventive service from failure. Have reviewers label outcomes without detector scores.
3. Reserve entire machines or sites for transfer testing. On each development machine split chronologically. Calibrate only with earlier inspected healthy data. Exclude windows spanning repair boundaries. Leave a gap at least as long as the feature and label overlap. Preserve a final untouched time block.
4. Before looking at results, select a useful minimum lead L and maximum lead U with maintenance staff. Group consecutive reviews per asset and mode into one episode. Freeze a cooldown rule. An unknown interval is an observation gap, never proof of recovery. For each confirmed event at F in order, match the earliest unmatched eligible episode starting in [F−U,F−L]. Match each episode at most once. If a component label is absent, report asset-level matching separately.
5. Report matched events / confirmed events, matched episodes / adjudicated episodes, false episodes per 720 eligible operating hours, unknown hours / scheduled hours and lead quantiles F−alert. Include missed events during unknown periods. Exclude unresolved and right-censored episodes from false counts and show their counts. Mark zero denominators undefined. Report results per site and operating regime.
6. For example, ten events, eight adjudicated episodes and six matches across 1,440 eligible hours yield 60% event recall, 75% episode precision and one false episode per 720 hours. This arithmetic example is independent of the simulation.
7. Compare with the current maintenance policy and a simple fixed limit at equal false-alert budgets. Estimate uncertainty by resampling entire assets with their histories, preserving paired detector outputs. Report the number of independent machines and events. Never bootstrap individual hourly readings as independent assets.
8. Choose operating thresholds on development data using customer-provided costs. For disjoint costs evaluate C = missed × cost_miss + unnecessary visits × cost_visit + late events × incremental_delay_cost. Report coverage separately. Reject any improvement driven by dropping difficult machines. Freeze choices before the final test.

## Forecast evaluation

At each forecast origin freeze the reference and its raw threshold m+6s. Follow that channel for five contiguous hours. A first crossing at the kth hourly observation locates the observed crossing in (k−1,k] under a sustained-crossing assumption. Report error to that interval as max(0,k−1−estimate,estimate−k). A complete five-hour follow-up without crossing is a false crossing forecast. A gap, repair, regime change or end of log censors evaluation. Count those separately. Track forecast availability among eligible origins and observed crossings with no prior warning. Report one forecast per episode as well as all origins to expose overlap.
