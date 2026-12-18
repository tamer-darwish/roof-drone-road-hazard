import json, math, statistics as st
from sight_distance import sight_distance, occlusion, ssd

heights = [1.08, 1.2, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
objects = {"pothole_0.10": 0.10, "debris_0.30": 0.30, "aashto_0.60": 0.60, "tyre_1.00": 1.00}
A_list = [2, 3, 4, 5, 6, 7, 8]
K_list = [10, 15, 20, 30, 40, 50, 60, 80, 100]

rows = []
for A_pct in A_list:
    for K in K_list:
        L = K * A_pct
        g1, g2 = A_pct / 200.0, -A_pct / 200.0
        for oname, h2 in objects.items():
            rec = {"A": A_pct, "K": K, "L": L, "object": oname, "h2": h2}
            for h1 in heights:
                S, unb = sight_distance(h1, h2, g1, g2, L)
                rec[f"S_{h1}"] = None if unb else round(S, 1)
                rec[f"unb_{h1}"] = unb
            rows.append(rec)

def summarise(rows, h1, h2key):
    dS, dS_pct, unb_share, n = [], [], 0, 0
    for r in rows:
        if r["object"] != h2key:
            continue
        S0 = r["S_1.2"]
        S1 = r[f"S_{h1}"]
        n += 1
        if r[f"unb_{h1}"]:
            unb_share += 1
            continue
        if S0 is None:
            continue
        dS.append(S1 - S0)
        dS_pct.append(100 * (S1 - S0) / S0)
    return {"n": n, "unbounded": unb_share,
            "dS_median": round(st.median(dS), 1) if dS else None,
            "dS_p10": round(sorted(dS)[max(0, int(0.1*len(dS)))], 1) if dS else None,
            "dS_p90": round(sorted(dS)[min(len(dS)-1, int(0.9*len(dS)))], 1) if dS else None,
            "dS_pct_median": round(st.median(dS_pct), 1) if dS_pct else None}

summary = {f"h{h1}_{k}": summarise(rows, h1, k) for h1 in [2.0, 3.0, 4.0] for k in objects}

# warning time table for a representative case
rep = [r for r in rows if r["A"] == 4 and r["K"] == 40 and r["object"] == "aashto_0.60"][0]
wt = []
for h1 in [2.0, 3.0, 4.0]:
    S0, S1 = rep["S_1.2"], rep[f"S_{h1}"]
    if S1 is None: 
        wt.append({"h1": h1, "note": "crest no longer limiting"}); continue
    for V in [50, 80, 110]:
        wt.append({"h1": h1, "V": V, "dS_m": round(S1 - S0, 1),
                   "dt_s": round((S1 - S0) / (V / 3.6), 2)})

occ = []
for Hb, name in [(1.4, "car"), (1.8, "SUV"), (2.6, "van"), (3.5, "truck")]:
    for db in [10, 15, 20, 30]:
        rec = {"blocker": name, "Hb": Hb, "db": db}
        for hs in [1.2, 2.0, 3.0, 4.0]:
            x = occlusion(hs, Hb, db)
            rec[f"vis_{hs}"] = None if math.isinf(x) else round(x, 1)
        occ.append(rec)

out = {"sweep": rows, "summary": summary, "warning_time": wt, "occlusion": occ,
       "ssd": {V: round(ssd(V), 1) for V in [50, 80, 110]}}
json.dump(out, open("/workspace/paper/results/geometry_sweep.json", "w"), indent=1)

print("Summary of sight-distance gain over 63 crest curves (A 2-8%, K 10-100):")
print(f"{'object':14s} {'sensor':>6s} {'n':>3s} {'unbounded':>9s} {'dS med':>8s} {'p10':>7s} {'p90':>7s} {'%med':>6s}")
for k, v in summary.items():
    print(f"{k:20s} {v['n']:3d} {v['unbounded']:9d} {str(v['dS_median']):>8s} {str(v['dS_p10']):>7s} {str(v['dS_p90']):>7s} {str(v['dS_pct_median']):>6s}")
print("\nWarning time, A=4%, K=40, L=160 m, 0.6 m object:")
for r in wt: print("  ", r)
print("\nSSD (m):", out["ssd"])
