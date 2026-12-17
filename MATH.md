# How the motor monitor makes a decision

Start with one question. At a comparable load, has a signal stayed unusually high for three hours? If so, the monitor suggests a review. It can also project when a rising signal might reach a second review threshold.

## 1. Select comparable measurements

Pass assess(healthy, recent) two lists in chronological order. Each row contains asset, hour (integer hour index by convention), load_pct, temp_c (°C), vibration_mm_s (velocity RMS in mm/s) and current_a (RMS amperes). Supply precomputed hourly readings. The engine does no waveform processing.

Use at least 20 known healthy rows and five recent rows. Across both lists, use one nonempty asset ID, consecutive hours including the boundary, finite numeric readings, load within [0,100] with a total spread ≤5 percentage points, and nonnegative vibration and current. Failed checks return unknown with null rul_hours. The caller must verify steady speed, sensor quality and baseline health. Freeze the healthy reference to keep gradual wear from becoming the new normal.

## 2. Scale each channel independently

For healthy readings H and latest five readings x₀ through x₄, oldest first, compute

    m   = median(H)
    MAD = median(|h − m| for h in H)
    s   = max(1.4826 × MAD, floor)
    zᵢ  = (xᵢ − m) / s

The median limits the effect of isolated outliers. The factor 1.4826 approximates the conversion from MAD to standard deviation for Gaussian data. The floor prevents a flat baseline from producing division by zero or excessive sensitivity.

| Channel | Scale floor | Review level when the floor dominates |
|---|---:|---:|
| temp_c | 1 °C | m + 3 °C |
| vibration_mm_s | 0.1 mm/s | m + 0.3 mm/s |
| current_a | 0.25 A | m + 0.75 A |

These are prototype settings. A score of 3 conveys a distance above baseline, with no calibrated probability attached.

## 3. Decide and explain

A channel enters alerts exactly when min(z₂,z₃,z₄) ≥ 3. This is one-sided. A drop or a single spike cannot trigger it. Any alert yields review. Otherwise valid input yields monitor. Only the last five recent samples affect scoring, although all rows are validated.

Keep every alert. The single action follows this priority order.

1. Vibration suggests reviewing bearing and alignment evidence.
2. Current suggests reviewing load and current history.
3. Temperature suggests reviewing cooling and ambient conditions.
4. No alerts means continue monitoring.

This priority selects a follow-up question. It cannot establish the cause. A monitor result does not certify equipment health.

## 4. Project a threshold crossing

Fit a straight line to the five scores at hourly indices 0 through 4. The mean index is 2. Least squares gives the slope in score units per hour.

    b = Σ((i − 2)(zᵢ − mean(z))) / Σ((i − 2)²)
      = (−2z₀ − z₁ + z₃ + 2z₄) / 10

Use the observed last score as the starting point. Solve z₄ + b × t = 6.

    hours_to_6z = (6 − z₄) / b

Return a number only for an alerted channel with strictly increasing scores, positive slope, 3 ≤ z₄ < 6 and t ≤ 5 hours. Otherwise return null, including when the threshold is already reached. A missing estimate does not clear an alert. Compare unrounded values first. Round the reported score and hours to two decimals. A very small positive time can round to zero.

## 5. Reproduce the synthetic example

The first 20 vibration readings equal 1.00 mm/s. MAD is zero and the floor sets s to 0.10 mm/s.

| Hour | Vibration in mm/s | Score |
|---:|---:|---:|
| 20 | 1.105 | 1.05 |
| 21 | 1.210 | 2.10 |
| 22 | 1.315 | 3.15 |
| 23 | 1.420 | 4.20 |
| 24 | 1.525 | 5.25 |

The last three scores pass. The slope is 10.5 / 10 = 1.05 per hour. The second threshold is 1.60 mm/s. At the current rate, (6 − 5.25) / 1.05 ≈ 0.71 hours, about 43 minutes. Temperature and current remain at baseline.

A useful operator message would be “Vibration has been elevated for three hourly readings. If the trend continues, it could reach the review threshold in about 43 minutes. Review bearing and alignment evidence.”

Never interpret this as time to failure. The engine always leaves rul_hours null. Estimating remaining useful life requires a defined failure endpoint and independent validation against observed outcomes.
