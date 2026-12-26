"""Analyze district metrics in separate time windows, calculate changes between periods and prioritize synthetic threshold alerts by district."""
from collections import defaultdict
from app import summarize

def run(data):
    periods = defaultdict(list)
    for row in data['observations']:
        periods[row['period']].append(row)
    timeline = []
    previous = {}
    changes = []
    for period in sorted(periods):
        current = summarize(periods[period])
        timeline.append({'period': period, 'districts': current})
        for district, metrics in current.items():
            if district in previous:
                changes.append({'period': period, 'district': district, 'delta': {k: round(metrics[k] - previous[district][k], 2) for k in ('traffic', 'energy', 'air')}})
        previous = current
    alerts = [{'period': r['period'], 'district': k, 'channels': v['alerts']} for r in timeline for k, v in r['districts'].items() if v['alerts']]
    return {'timeline': timeline, 'changes': changes, 'alerts': alerts, 'alert_count': len(alerts)}
