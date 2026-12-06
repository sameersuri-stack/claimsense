import json
for f in ["baseline_results", "results", "v2_results", "v3_results", "hard_results"]:
    d = json.load(open(f"evals/{f}.json"))
    n = len(d)
    ok = sum(r.get("decision_ok", r.get("ok", False)) for r in d)
    hit = sum(r.get("cite_hit", False) for r in d)
    err = sum(1 for r in d if r.get("error"))
    lat = sum(r.get("latency_s", 0) for r in d) / n
    print(f"{f}: n={n} decision={ok}/{n} cite={hit}/{n} errors={err} latency={lat:.1f}s")