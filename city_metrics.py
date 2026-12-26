from collections import defaultdict

def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['district']].append(r)
    out = {}
    for name, items in sorted(groups.items()):
        means = {k: round(sum((i[k] for i in items)) / len(items), 2) for k in ('traffic', 'energy', 'air')}
        out[name] = {**means, 'alerts': [k for k, limit in (('traffic', 80), ('energy', 100), ('air', 60)) if means[k] > limit]}
    return out
if __name__ == '__main__':
    print(summarize([{'district': 'A', 'traffic': 90, 'energy': 80, 'air': 40}, {'district': 'A', 'traffic': 80, 'energy': 90, 'air': 50}]))
