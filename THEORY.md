# Mathematics beyond the baseline

[MATH.md](MATH.md) specifies the active monitor. Sections 1–3 here explain it and the isolated experiment. Sections 4–7 are design options for future work. No waveform model, causal classifier or survival estimator is deployed.

## 1. Why a robust score can still fail

For standard Gaussian Z, P(|Z| ≤ q) = 2Φ(q)−1. Setting this equal to 0.5 gives q = Φ⁻¹(0.75) ≈ 0.67449. Dividing a Gaussian MAD by q gives the 1.4826 factor. With quantized readings MAD may vanish. The channel floor imposes a minimum scale in physical units. It must ultimately come from sensor repeatability and normal process variation.

If independent readings exceed a fixed threshold with probability p, a particular three-sample window exceeds throughout with probability p³. Over N readings, the expected count of such windows is (N−2)p³. Adjacent windows share two samples. They are dependent even when readings are independent. Real data also share a fitted baseline and temporal correlation. Never present p³ as a plant false-alarm rate.

A positive constant bias δ and a true sustained physical increase δ produce the same observation y = x + δ. A deterministic function of y alone must return the same answer for both histories. To distinguish them obtain independent evidence such as a second calibrated sensor, reference measurement, maintenance outcome or a change under controlled comparable operating conditions.

## 2. Why the forecast sometimes disappears

The baseline estimates b from the latest five points but anchors at the measured endpoint. For t = (6−z₄)/b the sensitivities are ∂t/∂z₄ = −1/b and ∂t/∂b = −(6−z₄)/b². Near zero slope a small change can dominate the estimate. In the worked example z₄ = 5.25. Holding it fixed while varying b from 0.8 to 1.3 gives 0.94 to 0.58 hours. This is a sensitivity range, not a calibrated interval.

For fixed independent equal-variance residuals the least-squares slope variance is σ²/10 because the centered hour indices have sum of squares 10. Baseline uncertainty, shared endpoint noise and selection for monotone windows violate a naive independence calculation. Validate intervals using chronological held-out residuals and coverage before publishing any confidence level.

## 3. Experimental two-sided CUSUM

[shadow.py](shadow.py) keeps the same reference median, MAD and floors. For an ideal shift from a standard normal mean of zero to δ, the single-reading log likelihood ratio is δz − δ²/2. Divide by positive δ to get z − δ/2. The experiment sets δ = 1, so k = 0.5. It clips extreme scores to limit the influence of a single spike. This changes the likelihood interpretation. The threshold 8 is a design choice.

    u = min(3, max(−3, z))
    up[t]   = max(0, up[t−1]   + u − 0.5)
    down[t] = max(0, down[t−1] − u − 0.5)
    review when max(up[t], down[t]) ≥ 8 for any channel

Both accumulators start at zero. A constant z = 1.5 adds one per sample, reaching eight in eight readings. A single z = 20 adds only 2.5. Ten saturated positive readings accumulate 25. With subsequent z = 0 the accumulator loses 0.5 per hour. At hour 34 after recovery the value is still 8. It takes 35 hours to fall below the review threshold. This explains the long tail in the recovery experiment.

The reference gate rejects any channel whose first and last five reference medians differ by more than three floors. The runtime gate compares each load separately to the reference range. It clears accumulated history on a missing hour or incompatible load. At least five consecutive compatible rows are required. A constant channel across the latest five rows suppresses the entire output. This check does not clear accumulator history. A malformed row, mixed asset or non-increasing timestamp rejects the entire supplied prefix. The current implementation recomputes the prefix for clarity. It is linear per call and quadratic over a growing replay.

## 4. Proposed operating-condition correction

For each asset and sensor fit expected value from confirmed healthy periods. A first candidate is temperature = β₀ + β₁ ambient + β₂ current² + β₃ speed + ε. Center and scale predictors using training data only. Fit least squares or ridge with the intercept unpenalized. Inspect residuals by load, speed, cooling state and time since startup. Compare against simple regime medians. Abstain outside supported operating conditions. Current can itself be a fault symptom, so retain an independent raw-current channel and compare models with and without it.

A possible thermal model is C dT/dt = P_loss − (T−T_ambient)/R. With constant inputs over Δt, a = exp(−Δt/(RC)) gives T_next = aT + (1−a)(T_ambient + R P_loss). R is K/W, C is J/K and Δt is seconds. For a temperature rise of 10 K and steady target rise of 20 K, one time constant predicts 20−10/e ≈ 16.32 K. Validate the lag during warm-up and cooldown. Unknown loss power confounds thermal resistance. Treat residuals as evidence for inspection.

## 5. Proposed waveform features

Hourly velocity RMS cannot recover a vibration spectrum. Request raw evenly sampled acceleration or velocity, sample rate, sensor axis, calibration, anti-alias filtering and speed metadata. Retain the distinction between acceleration and velocity. Reject clipped and gapped records before spectral analysis.

For N samples remove the mean to get d. Compute RMS = √mean(d²), crest factor = max|d|/RMS, and Pearson kurtosis = mean(d⁴)/mean(d²)². With zero energy the last two are undefined. A full-cycle sine with peak 2 has RMS √2, crest factor √2 and Pearson kurtosis 1.5 for sufficiently dense uniform samples. Use this as a fixture.

For a window w and unnormalized FFT X of wd, the bin frequency is k f_s/N. For a real signal, one-sided power spectral density is |X[k]|²/(f_s Σw²), doubled except DC and the Nyquist bin for even N. Integrate by multiplying the band sum by f_s/N. Check total power against Σ(wd)²/Σw². For a rotating shaft at r RPM, order = frequency/(r/60). Reject zero speed and use tachometer-based resampling when speed changes materially within a window. Compare candidate peaks to speed harmonics and measured geometry before assigning a component.

## 6. Proposed evidence ranking

Begin with competing explanations. High vibration could reflect mounting, alignment, sensor bias, speed or mechanical wear. A temperature rise could reflect ambient conditions, loading, cooling or sensor placement. Record a supporting observation, a contradictory observation and a discriminating measurement for each hypothesis. Do not count correlated features from the same waveform as independent votes.

With labeled events, posterior odds equal prior odds times the joint likelihood ratio. At a hypothetical prior of 1% and likelihood ratio 10 the posterior is 10/(99+10) ≈ 9.17%. Even a strong signal can leave substantial ambiguity. Use held-out reliability curves and Brier score mean((p−outcome)²) before exposing probabilities. Without labels return hypotheses and missing evidence.

## 7. Proposed remaining-life estimation

Define time zero, failure mode, service reset, time scale and censoring reason before fitting. For independent right censoring, a survival model contributes f(t) for observed failures and S(t) for censored histories. With event indicator d, log likelihood sums d log f(t) + (1−d) log S(t). Preventive replacements driven by the same warning can make censoring informative. Model competing events or report sensitivity to that assumption.

For a simple Weibull example S(t) = exp(−(t/η)^κ), with positive scale η and shape κ. Given survival to age a, the probability of failure within h is 1−S(a+h)/S(a). The conditional median additional life is η((a/η)^κ + ln 2)^(1/κ) − a. For κ = 1 it is η ln 2 regardless of age. This check catches confusion between total age and additional life. No values of η or κ are fitted here. A fleet age model alone cannot supply individualized remaining life. Keep rul_hours null.
