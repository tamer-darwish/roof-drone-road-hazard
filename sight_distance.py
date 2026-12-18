"""
Sight-distance model for a roof-mounted sensor vs a driver's eye.
Exact solution of the crest vertical-curve geometry, validated against
AASHTO/INDOT design controls (eye 1.08 m, object 0.60 m, K = S^2/658).
All lengths in metres, grades in percent.
"""
import json, math
from scipy.optimize import brentq, minimize_scalar

def road_elev(x, g1, g2, L):
    """Elevation of the road surface along a crest vertical curve.
    x measured from the BVC (start of curve). g1, g2 are decimals."""
    A = g1 - g2
    if x <= L:
        return g1 * x - (A / (2.0 * L)) * x * x
    yL = g1 * L - (A / 2.0) * L
    return yL + g2 * (x - L)

def critical_slope(h1, g1, g2, L):
    """Slope of the shallowest sight line from the eye that clears the curve,
    and the x where it touches the road."""
    A = g1 - g2
    if A <= 0:
        return g1, 0.0
    xt = math.sqrt(2.0 * L * h1 / A)
    if xt > L:                      # tangent point beyond the curve end
        xt = L
    m = (road_elev(xt, g1, g2, L) - h1) / xt
    return m, xt

def sight_distance(h1, h2, g1, g2, L, smax=5000.0):
    """Distance from the eye at the BVC at which an object of height h2 first
    becomes visible over the crest. Returns (S, unbounded_flag)."""
    m, xt = critical_slope(h1, g1, g2, L)
    if m <= g2:                     # road falls away faster than the sight line
        return smax, True
    def f(S):
        return h1 + m * S - (road_elev(S, g1, g2, L) + h2)
    lo = xt
    hi = max(xt * 1.5, xt + 5.0)
    while f(hi) < 0 and hi < smax:
        hi *= 1.5
    if hi >= smax:
        return smax, True
    return brentq(f, lo, hi, xtol=1e-6), False

def aashto_S(h1, h2, A_pct, L):
    """AASHTO approximate crest sight distance (piecewise)."""
    C = 100.0 * (math.sqrt(2 * h1) + math.sqrt(2 * h2)) ** 2
    S1 = math.sqrt(L * C / A_pct)
    if S1 <= L:
        return S1
    return L / 2.0 + C / A_pct

def ssd(V_kmh, t=2.5, a=3.4, G=0.0):
    """AASHTO stopping sight distance, metric."""
    v = V_kmh / 3.6
    return 0.278 * V_kmh * t + v * v / (2 * a) + 0.0 * G

def occlusion(hs, Hb, db):
    """First visible ground distance behind a blocker of height Hb at distance db."""
    if hs <= Hb:
        return math.inf
    return db * hs / (hs - Hb)

if __name__ == "__main__":
    out = {}

    # validation 1: SSD table (INDOT Fig 42-1A)
    table = {20: 18.5, 30: 31.2, 40: 46.2, 50: 63.5, 60: 83.0, 70: 104.9,
             80: 129.0, 90: 155.5, 100: 184.2, 110: 215.3, 120: 248.6}
    val = []
    for V, ref in table.items():
        s = ssd(V)
        val.append({"V_kmh": V, "published_m": ref, "computed_m": round(s, 1),
                    "err_pct": round(100 * (s - ref) / ref, 2)})
    out["ssd_validation"] = val

    # validation 2: crest K values (INDOT Fig 44-3A): K = S^2/658
    kv = []
    for V, S in [(50, 65), (70, 130), (90, 185), (110, 220)]:
        A = 6.0
        L = S * S / 658.0 * A
        S_exact, _ = sight_distance(1.08, 0.60, A / 200.0, -A / 200.0, L)
        kv.append({"V_kmh": V, "target_S": S, "exact_S": round(S_exact, 1),
                   "err_pct": round(100 * (S_exact - S) / S, 2), "L": round(L, 1),
                   "K": round(S * S / 658.0, 1)})
    out["crest_validation"] = kv

    heights = [1.2, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    objects = {"pothole_0.10": 0.10, "debris_0.30": 0.30, "aashto_0.60": 0.60, "tyre_1.00": 1.00}
    curves = [(4.0, 20), (4.0, 40), (4.0, 60), (4.0, 80), (6.0, 30), (6.0, 60)]  # (A %, K)

    grid = {}
    for A_pct, K in curves:
        L = K * A_pct
        for oname, h2 in objects.items():
            row = {}
            for h1 in heights:
                S, unb = sight_distance(h1, h2, A_pct / 200.0, -A_pct / 200.0, L)
                row[str(h1)] = None if unb else round(S, 1)
            grid[f"A{A_pct}_K{K}_L{int(L)}_{oname}"] = row
    out["sight_distance_grid"] = grid

    speeds = [50, 80, 110]
    gains = []
    for A_pct, K in curves:
        L = K * A_pct
        for oname, h2 in objects.items():
            S0, unb0 = sight_distance(1.2, h2, A_pct / 200.0, -A_pct / 200.0, L)
            for h1 in [2.0, 3.0, 4.0]:
                S1, unb1 = sight_distance(h1, h2, A_pct / 200.0, -A_pct / 200.0, L)
                if unb0 or unb1:
                    continue
                dS = S1 - S0
                gains.append({"A": A_pct, "K": K, "L": L, "object": oname, "h1": h1,
                              "S_eye": round(S0, 1), "S_sensor": round(S1, 1),
                              "dS_m": round(dS, 1),
                              "dt_s_50": round(dS / (50 / 3.6), 2),
                              "dt_s_80": round(dS / (80 / 3.6), 2),
                              "dt_s_110": round(dS / (110 / 3.6), 2)})
    out["warning_gain"] = gains

    occ = []
    for Hb, name in [(1.4, "car"), (1.8, "SUV"), (2.6, "van"), (3.5, "truck")]:
        for db in [10, 15, 20, 30]:
            rec = {"blocker": name, "Hb": Hb, "db": db}
            for hs in [1.2, 2.0, 3.0, 4.0]:
                x = occlusion(hs, Hb, db)
                rec[f"vis_{hs}"] = None if math.isinf(x) else round(x, 1)
            occ.append(rec)
    out["occlusion"] = occ

    json.dump(out, open("/workspace/paper/results/geometry.json", "w"), indent=1)

    print("SSD validation:")
    for r in val:
        print(f"  {r['V_kmh']:3d}  pub {r['published_m']:6.1f}  calc {r['computed_m']:6.1f}  err {r['err_pct']:+.2f}%")
    print("\nCrest K validation (target vs exact solver):")
    for r in kv:
        print(f"  {r['V_kmh']:3d} km/h  K={r['K']:5.1f}  L={r['L']:6.1f}  target {r['target_S']:5.1f}  exact {r['exact_S']:6.1f}  err {r['err_pct']:+.1f}%")
    print("\nSight distance (m), eye/sensor height across the top:")
    print("  " + " " * 34 + "  ".join(f"{h:>7}" for h in heights))
    for k, row in grid.items():
        print(f"  {k:32s}  " + "  ".join(("%7.1f" % v if v else "   none") for v in row.values()))
    print("\nWarning gain (A=4%, K=40, L=160, object 0.6 m):")
    for r in gains:
        if r["A"] == 4.0 and r["K"] == 40 and r["object"] == "aashto_0.60":
            print(f"  sensor {r['h1']} m: S {r['S_eye']} -> {r['S_sensor']} m, +{r['dS_m']} m = +{r['dt_s_50']} s at 50, +{r['dt_s_80']} s at 80, +{r['dt_s_110']} s at 110 km/h")
    print("\nOcclusion, first visible ground distance (m):")
    for r in occ:
        print(f"  {r['blocker']:5s} H={r['Hb']} at {r['db']:2d} m  eye1.2={r['vis_1.2']}  2m={r['vis_2.0']}  3m={r['vis_3.0']}  4m={r['vis_4.0']}")
