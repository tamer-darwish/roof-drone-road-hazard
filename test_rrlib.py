"""Self-test: no GPU, no torch. Verifies label parsing, IoU, matching and binning."""
from rrlib import load_labels, iou, match, bin_stats
import tempfile, os

assert abs(iou((0, 0, 10, 10), (0, 0, 10, 10)) - 1.0) < 1e-9
assert abs(iou((0, 0, 10, 10), (5, 0, 15, 10)) - 1/3) < 1e-6
assert iou((0, 0, 10, 10), (20, 20, 30, 30)) == 0.0

d = tempfile.mkdtemp()
p = os.path.join(d, "a.txt")
open(p, "w").write("0 0.5 0.5 0.2 0.1\n2 0.25 0.25 0.1 0.1\n")
gts = load_labels(p, 100, 100)
assert len(gts) == 2
assert abs(gts[0][1] - 40) < 1e-6 and abs(gts[0][4] - 55) < 1e-6

hit = match(gts, [gts[0]], 0.3)
assert hit == [True, False], hit
recs = ([("D00", 4.0, False)] * 5 + [("D00", 9.0, True)] * 5 +
        [("D10", 12.0, True)] * 4 + [("D10", 12.0, False)] * 1)
st = bin_stats(recs)
assert st[0]["lo"] == 0 and st[0]["n"] == 5 and st[0]["recall"] == 0.0
assert any(s["lo"] == 8 and s["recall"] == 1.0 for s in st)
print("rrlib self-test passed:", st)
