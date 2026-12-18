import json, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sight_distance import sight_distance

d = json.load(open("/workspace/paper/results/geometry_sweep.json"))
heights = [1.2, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]

fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))

# (a) sight distance vs sensor height, object 0.6 m
ax = axes[0]
for A, K, style in [(4, 20, "-o"), (4, 40, "-s"), (4, 60, "-^"), (6, 40, "-d")]:
    L = K * A
    ys = []
    for h in heights:
        S, unb = sight_distance(h, 0.6, A/200.0, -A/200.0, L)
        ys.append(S if not unb else float('nan'))
    ax.plot(heights, ys, style, label=f"A={A}%, K={K} (L={L} m)")
ax.set_xlabel("sensor height above road (m)")
ax.set_ylabel("sight distance to a 0.6 m object (m)")
ax.set_title("(a) Crest vertical curve, object 0.6 m")
ax.axvline(1.2, color="grey", ls=":", lw=1)
ax.text(1.23, ax.get_ylim()[1]*0.05, "driver eye", fontsize=8, color="grey")
ax.legend(fontsize=8)
ax.grid(alpha=.3)

# (b) warning time gain
ax = axes[1]
h3 = [2.0, 3.0, 4.0]
for obj, key in [(0.1, "pothole"), (0.6, "0.6 m object")]:
    med = []
    for h in h3:
        med.append(d["summary"][f"h{h}_{'pothole_0.10' if obj==0.1 else 'aashto_0.60'}"]["dS_median"])
    for V, ls in [(50, "-"), (80, "--"), (110, ":")]:
        ax.plot(h3, [m/(V/3.6) for m in med], ls, marker="o", label=f"{key}, {V} km/h")
ax.set_xlabel("sensor height (m)")
ax.set_ylabel("median extra warning time (s)")
ax.set_title("(b) Median gain over 63 crest curves")
ax.legend(fontsize=7)
ax.grid(alpha=.3)

# (c) occlusion
ax = axes[2]
for Hb, name, c in [(1.4, "car 1.4 m", "tab:blue"), (1.8, "SUV 1.8 m", "tab:orange"), (2.6, "van 2.6 m", "tab:green")]:
    for hs, ls in [(1.2, ":"), (2.0, "--"), (3.0, "-")]:
        xs = [10, 15, 20, 30]
        ys = []
        for db in xs:
            x = db*hs/(hs-Hb) if hs > Hb else float('nan')
            ys.append(x)
        ax.plot(xs, ys, ls, color=c, marker="o", ms=3,
                label=f"{name}, sensor {hs} m" if hs in (1.2, 3.0) else None)
ax.set_xlabel("distance to blocker (m)")
ax.set_ylabel("first visible ground distance (m)")
ax.set_title("(c) Occlusion behind a lead vehicle")
ax.legend(fontsize=6)
ax.grid(alpha=.3)

plt.tight_layout()
plt.savefig("/workspace/paper/results/fig1_geometry.png", dpi=150)
print("saved")
