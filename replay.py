"""Synthetic decision audit. Run python replay.py > RESULTS.md."""
from collections import Counter
from random import Random
from statistics import median
from pdm import assess
from shadow import assess_shadow

CASES = ('healthy', 'spike', 'drift', 'slow', 'drop', 'bias', 'hot_room',
         'load_shift', 'missing', 'flat_sensor', 'contamination', 'noisy', 'recovery', 'quantized')
START, ONSET, END = 24, 36, 60
SEEDS = 40


def fixture(case, seed):
    """Each seed uses matched noise across interventions."""
    if case not in CASES:
        raise ValueError(case)
    rng = Random(seed)
    rows = []
    for h in range(END + 1):
        t = max(0, h - ONSET + 1)
        v = 1 + rng.uniform(-.035, .035)
        temp = 50 + rng.uniform(-.4, .4)
        current = 8 + rng.uniform(-.08, .08)
        load = 70
        if case == 'noisy':
            v += rng.uniform(-.45, .45)
        if case == 'contamination' and h < START:
            v += .05 * h
        if case == 'spike' and h == ONSET:
            v += .8
        if case in ('drift', 'missing', 'load_shift', 'contamination', 'noisy'):
            v += .04 * t
        if case == 'slow':
            v += .01 * t
        if case == 'drop' and t:
            current -= 2
        if case == 'recovery' and 1 <= t <= 10:
            v += .5
        if case == 'quantized':
            temp = round(temp)
        if case == 'bias' and t:
            v += .5
        if case == 'hot_room' and t:
            temp += 5
        if case == 'load_shift' and t:
            load = 85
        if case == 'flat_sensor' and t:
            v = 1
        if case == 'missing' and h == ONSET + 5:
            continue
        rows.append(dict(asset='SIM', hour=h, load_pct=load, temp_c=temp,
                         vibration_mm_s=v, current_a=current))
    return rows


def replay(rows, detector=assess):
    """Return all decisions, including absent hours. No future features."""
    healthy = [r for r in rows if r['hour'] < START]
    by_hour = {r['hour']: r for r in rows if r['hour'] >= START}
    out = []
    for h in range(START + 4, END + 1):
        prefix = [by_hour[i] for i in range(START, h+1) if i in by_hour]
        if h not in by_hour:
            result = dict(status='unknown', rul_hours=None)
        else:
            result = detector(healthy, prefix)
        out.append((h, result))
    return out


def summarize(trace):
    after = [(h, r) for h, r in trace if h >= ONSET]
    count = Counter(r['status'] for _, r in after)
    first = next((h-ONSET for h, r in after if r['status']=='review'), None)
    forecasts = sum(any(e.get('hours_to_6z') is not None for e in
                        r.get('evidence', {}).values()) for _, r in after)
    return count, first, forecasts


def table(detector):
    lines = ['# Synthetic stress test', '',
             'Regenerate with `python replay.py > RESULTS.md`. Read [the protocol](VALIDATION.md) before interpreting counts.', '',
             f'{SEEDS} runs per row × {END-ONSET+1} post-change hourly decisions. Delay is hours from onset among runs with a review. Forecasts count hours with any numeric projection.', '',
             '| Case | Runs with review | Median delay (h) | Review hours | Unknown hours | Forecast hours |',
             '|---|---:|---:|---:|---:|---:|']
    for case in CASES:
        counts = Counter()
        delays = []
        forecasts = 0
        for seed in range(SEEDS):
            c, d, n = summarize(replay(fixture(case, seed), detector))
            counts.update(c)
            if d is not None:
                delays.append(d)
            forecasts += n
        delay = median(delays) if delays else '—'
        lines.append(f"| {case} | {len(delays)} | {delay} | {counts['review']} | {counts['unknown']} | {forecasts} |")
    return '\n'.join(lines)


def report():
    base = table(assess)
    shadow = table(assess_shadow).splitlines()[6:]
    return base + "\n\n## Experimental detector (no forecast output)\n\n" + "\n".join(shadow)


if __name__ == '__main__':
    print(report())
