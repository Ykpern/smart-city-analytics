from city_metrics import summarize
r = summarize([{'district': 'A', 'traffic': 90, 'energy': 10, 'air': 50}, {'district': 'A', 'traffic': 80, 'energy': 30, 'air': 70}])
assert r['A'] == {'traffic': 85.0, 'energy': 20.0, 'air': 60.0, 'alerts': ['traffic']}
print('City aggregation tests passed')
