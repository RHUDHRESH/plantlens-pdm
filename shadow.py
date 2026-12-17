"""Experimental quality checks and two-sided cumulative change detector."""
from math import isfinite
from statistics import median
from pdm import FLOORS


def valid(row):
    try:
        numeric = [row[k] for k in (*FLOORS, 'load_pct')]
        return (isinstance(row['asset'], str) and bool(row['asset'].strip())
                and type(row['hour']) is int
                and all(type(x) in (int, float) and isfinite(x) for x in numeric)
                and 0 <= row['load_pct'] <= 100
                and min(row['vibration_mm_s'], row['current_a']) >= 0)
    except (TypeError, KeyError, OverflowError):
        return False


def unknown(reason):
    return dict(status='unknown', reason=reason, rul_hours=None)


def assess_shadow(healthy, recent):
    """Recompute from an ordered prefix. Never modifies the inputs."""
    if len(healthy) < 20 or len(recent) < 5:
        return unknown('insufficient_history')
    if not all(valid(r) for r in healthy):
        return unknown('invalid_reference')
    if any(b['hour'] != a['hour']+1 for a,b in zip(healthy, healthy[1:])):
        return unknown('reference_gap')
    asset = healthy[0]['asset']
    if any(r['asset'] != asset for r in healthy):
        return unknown('mixed_reference')
    low, high = min(r['load_pct'] for r in healthy), max(r['load_pct'] for r in healthy)
    if high-low > 5:
        return unknown('reference_load')
    model = {}
    for key, floor in FLOORS.items():
        values = [r[key] for r in healthy]
        center = median(values)
        scale = max(floor, 1.4826*median(abs(v-center) for v in values))
        if abs(median(values[-5:])-median(values[:5])) > 3*floor:
            return unknown('reference_shift')
        model[key] = center, scale
    segment = []
    previous = healthy[-1]['hour']
    reason = 'warmup'
    for r in recent:
        if not valid(r):
            return unknown('invalid_sample')
        if r['asset'] != asset:
            return unknown('mixed_assets')
        if r['hour'] <= previous:
            return unknown('time_order')
        if r['hour'] != previous+1:
            segment = []
            reason = 'gap_warmup'
        previous = r['hour']
        if max(high, r['load_pct']) - min(low, r['load_pct']) > 5:
            segment = []
            reason = 'load_mismatch'
            continue
        segment.append(r)
    if len(segment) < 5:
        return unknown(reason)
    evidence = {}
    alerts = []
    for key, (center, scale) in model.items():
        if len({r[key] for r in segment[-5:]}) == 1:
            return unknown('constant_' + key)
        up = down = 0.
        for r in segment:
            z = (r[key]-center)/scale
            clipped = max(-3., min(3., z))
            up = max(0., up + clipped - .5)
            down = max(0., down - clipped - .5)
        evidence[key] = dict(z=z, up=up, down=down)
        if max(up, down) >= 8:
            alerts.append(key)
    return dict(status='review' if alerts else 'monitor', alerts=alerts,
                evidence=evidence, asset=asset, rul_hours=None)
