"""Read-only motor condition monitoring. Python 3.10+."""
import json
from math import isfinite
from statistics import median, linear_regression

FLOORS = {'temp_c': 1, 'vibration_mm_s': .1, 'current_a': .25}


def assess(healthy, recent):
    """One asset, one steady load band, hourly observations."""
    unknown = dict(status='unknown', rul_hours=None)
    if len(healthy) < 20 or len(recent) < 5:
        return unknown
    rows = healthy + recent
    try:
        if not rows[0]['asset'] or len({r['asset'] for r in rows}) != 1:
            return unknown
        for r in rows:
            if not all(isfinite(r[k]) for k in [*FLOORS, 'hour', 'load_pct']):
                return unknown
            if not 0 <= r['load_pct'] <= 100 or min(r['current_a'], r['vibration_mm_s']) < 0:
                return unknown
        loads = [r['load_pct'] for r in rows]
        if max(loads)-min(loads) > 5:
            return unknown
        if any(b['hour']-a['hour'] != 1 for a,b in zip(rows, rows[1:])):
            return unknown
    except (TypeError, KeyError, ValueError):
        return unknown

    evidence = {}
    alerts = []
    for key, floor in FLOORS.items():
        center = median(r[key] for r in healthy)
        scale = max(floor, 1.4826*median(abs(r[key]-center) for r in healthy))
        z = [(r[key]-center)/scale for r in recent[-5:]]
        slope, _ = linear_regression(range(5), z)
        eta = None
        if min(z[-3:]) >= 3:
            alerts.append(key)
            if 3 <= z[-1] < 6 and slope > 0 and all(a < b for a,b in zip(z,z[1:])):
                hours = (6-z[-1])/slope
                if hours <= 5:
                    eta = round(hours, 2)
        evidence[key] = dict(baseline=center, observed=recent[-1][key],
                             z=round(z[-1], 2), hours_to_6z=eta)
    action = 'Continue monitoring'
    if 'vibration_mm_s' in alerts:
        action = 'Review bearing and alignment evidence with maintenance team'
    elif 'current_a' in alerts:
        action = 'Review load and current history'
    elif 'temp_c' in alerts:
        action = 'Review cooling and ambient conditions'
    return dict(asset=rows[0]['asset'], status='review' if alerts else 'monitor',
                alerts=alerts, evidence=evidence, action=action, rul_hours=None)


def demo():
    return [dict(asset='SIM-MOTOR', hour=i, load_pct=70, current_a=8,
                 temp_c=50, vibration_mm_s=1+max(0,i-19)*.105) for i in range(25)]


if __name__ == '__main__':
    rows = demo()
    print(json.dumps(assess(rows[:20], rows[20:]), indent=2))
