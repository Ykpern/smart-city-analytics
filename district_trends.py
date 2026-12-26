"""District-level period comparison and normalized metric change."""

from collections import defaultdict

def analyze(data):
    districts=defaultdict(list)
    for row in data["observations"]: districts[row["district"]].append(row)
    rows=[]
    for name,observations in sorted(districts.items()):
        observations.sort(key=lambda r:r["period"])
        first,last=observations[0],observations[-1]
        metrics={}
        for key in ("traffic","energy","air"):
            delta=last[key]-first[key]
            metrics[key]={"delta":delta,"percent_change":round(100*delta/first[key],2) if first[key] else None}
        rows.append({"district":name,"periods":len(observations),"changes":metrics})
    return {"districts":rows,"comparable_districts":sum(x["periods"]>1 for x in rows)}
