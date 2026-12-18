"""Hazard-zone scenario, version 3 (two-tier distance query).

Tier 1: one batched subscription call per step gives speed, acceleration and the
current edge of every vehicle.
Tier 2: the authoritative driving distance to the hazard is requested only for
vehicles standing on the hazard edge or on one of the two edges before it.

Metrics are computed from the speed profile, not from SUMO's per-step
acceleration, which clips at the vehicle limit.
"""
import os, sys, json, math, subprocess, statistics as st
import xml.etree.ElementTree as ET
import traci
from traci import constants as tc

TOOLS = os.path.expanduser("~/.local/lib/python3.10/site-packages/sumo/tools")
SUMO = os.path.expanduser("~/.local/bin/sumo")
NET = os.environ.get("NET", "/workspace/paper/sumo/net2.net.xml")
PREFIX = os.environ.get("PREFIX", "minya")
OUT = os.environ.get("OUT", "/workspace/paper/results/sumo_zone3.json")
END = 900
D_WARN = 60.0
V_ZONE = 7.0
ZONE_LEN = 30.0

def build_demand():
    if not os.path.exists(f"{PREFIX}_demand.rou.xml"):
        subprocess.run([sys.executable, f"{TOOLS}/randomTrips.py", "-n", NET, "-o", f"{PREFIX}_trips.xml",
                        "-e", str(END), "-p", "1.5", "--seed", "42"], check=True, capture_output=True)
        subprocess.run([os.path.expanduser("~/.local/bin/duarouter"), "-n", NET, "-r", f"{PREFIX}_trips.xml",
                        "-o", f"{PREFIX}_demand.rou.xml", "--ignore-errors", "--seed", "42"], check=True, capture_output=True)
    return f"{PREFIX}_demand.rou.xml"

def net_info():
    root = ET.parse(NET).getroot()
    pred = {}
    for c in root.findall("connection"):
        pred.setdefault(c.get("to"), set()).add(c.get("from"))
    L = {}
    for e in root.findall("edge"):
        if e.get("function") == "internal":
            continue
        lanes = [float(l.get("length", 0)) for l in e.findall("lane")]
        L[e.get("id")] = max(lanes) if lanes else 0.0
    return pred, L

def pick_edge(L, pred):
    cnt = {}
    for v in ET.parse(f"{PREFIX}_demand.rou.xml").getroot().findall("vehicle"):
        for e in v.find("route").get("edges").split():
            cnt[e] = cnt.get(e, 0) + 1
    cands = [e for e in cnt if L.get(e, 0) > 150 and cnt[e] > 20 and pred.get(e)]
    best = max(cands or list(cnt), key=lambda e: cnt[e])
    return best, round(0.5 * L[best], 1), cnt[best]

def candidates(inc, pred, depth=3):
    seen = {inc}
    frontier = {inc}
    for _ in range(depth):
        nxt = set()
        for e in frontier:
            nxt |= pred.get(e, set())
        nxt -= seen
        seen |= nxt
        frontier = nxt
    return seen

def run(seed, warned, d_driver, inc, inc_pos, cand, tag):
    trip = f"trip_{PREFIX}_{tag}.xml"
    traci.start([SUMO, "-n", NET, "--route-files", f"{PREFIX}_demand.rou.xml", "-e", str(END), "--seed", str(seed),
                 "--no-step-log", "true", "--no-warnings", "true", "--time-to-teleport", "-1",
                 "--tripinfo-output", trip], label=tag)
    subs = set()
    rec = {}
    try:
        while traci.simulation.getTime() < END:
            traci.simulationStep()
            for v in traci.vehicle.getIDList():
                if v not in subs:
                    traci.vehicle.subscribe(v, [tc.VAR_SPEED, tc.VAR_ROAD_ID])
                    subs.add(v)
            res = traci.vehicle.getAllSubscriptionResults()
            for v, d in res.items():
                road = d.get(tc.VAR_ROAD_ID)
                if road not in cand:
                    continue
                try:
                    dist = traci.vehicle.getDrivingDistance(v, inc, inc_pos)
                except Exception:
                    continue
                sp = d.get(tc.VAR_SPEED, 0.0)
                r = rec.setdefault(v, {"max_dec": 0.0, "v_entry": None, "v_prev": sp})
                if r["v_prev"] is not None:
                    r["max_dec"] = max(r["max_dec"], (r["v_prev"] - sp) / 1.0)
                r["v_prev"] = sp
                if dist <= 0.5:
                    if road == inc and r["v_entry"] is None:
                        r["v_entry"] = sp
                    continue
                if r["v_entry"] is None and sp > 0.5:
                    d_react, a_max = (D_WARN, 3.0) if warned else (d_driver, 6.0)
                    if dist < d_react:
                        need = (sp ** 2 - V_ZONE ** 2) / (2 * max(dist - 2, 0.5))
                        if need > 0:
                            a_use = min(max(need, 0.5), a_max)
                            target = max(V_ZONE, sp - a_use * 1.0)
                            if sp > target:
                                traci.vehicle.slowDown(v, target, 1.0)
    finally:
        traci.close()
    dur, tloss = {}, {}
    for t in ET.parse(trip).getroot().findall("tripinfo"):
        dur[t.get("id")] = float(t.get("duration")); tloss[t.get("id")] = float(t.get("timeLoss"))
    ent = {v: r for v, r in rec.items() if r["v_entry"] is not None}
    decs = sorted(r["max_dec"] for r in ent.values())
    ves = sorted(r["v_entry"] for r in ent.values())
    return {"entered": len(ent),
            "median_max_dec": round(st.median(decs), 2) if decs else 0,
            "p90_max_dec": round(decs[int(0.9 * (len(decs) - 1))], 2) if decs else 0,
            "mean_v_entry": round(st.mean(ves), 2) if ves else 0,
            "median_v_entry": round(st.median(ves), 2) if ves else 0,
            "frac_over_40kmh": round(sum(1 for x in ves if x > 11.1) / max(1, len(ves)), 3),
            "mean_duration": round(st.mean([dur[v] for v in ent if v in dur]), 1) if any(v in dur for v in ent) else 0,
            "mean_timeloss": round(st.mean([tloss[v] for v in ent if v in tloss]), 1) if any(v in tloss for v in ent) else 0,
            "throughput_per_h": round(len(ent) / (END / 3600.0), 1),
            "ids": sorted(ent)}

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    build_demand()
    pred, L = net_info()
    inc, inc_pos, traffic = pick_edge(L, pred)
    cand = candidates(inc, pred)
    print(f"hazard edge {inc}, zone at {inc_pos} m of {L[inc]:.0f} m, {traffic} vehicles traverse, {len(cand)} candidate edges")
    out_path = OUT
    out = json.load(open(out_path)) if os.path.exists(out_path) else {
        "edge": inc, "zone_pos": inc_pos, "d_warn_provisional": D_WARN,
        "v_zone_kmh": round(V_ZONE * 3.6, 1), "runs": []}
    for s in range(start, start + n):
        row = {"seed": s}
        for label, warned, ddrv in [("base20", False, 20.0), ("base25", False, 25.0),
                                    ("base30", False, 30.0), ("warn", True, 25.0)]:
            row[label] = run(s, warned, ddrv, inc, inc_pos, cand, f"{label}{s}")
        out["runs"].append(row)
        b, w = row["base25"], row["warn"]
        print(f" seed {s} base25: n={b['entered']} v={b['mean_v_entry']} dec={b['median_max_dec']}/{b['p90_max_dec']} over40={b['frac_over_40kmh']} dur={b['mean_duration']}")
        print(f"          warn  : n={w['entered']} v={w['mean_v_entry']} dec={w['median_max_dec']}/{w['p90_max_dec']} over40={w['frac_over_40kmh']} dur={w['mean_duration']}")
        json.dump(out, open(out_path, "w"), indent=1)
    print("saved")
