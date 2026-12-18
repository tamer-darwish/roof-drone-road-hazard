"""Pure helper functions for the detection-range evaluation (no torch needed)."""
import os, math

def load_labels(txt_path, img_w, img_h):
    """Read a YOLO label file -> list of (cls, x1, y1, x2, y2) in pixels."""
    out = []
    if not os.path.exists(txt_path):
        return out
    with open(txt_path) as f:
        for line in f:
            p = line.split()
            if len(p) < 5:
                continue
            c = int(float(p[0]))
            cx, cy, w, h = [float(v) for v in p[1:5]]
            out.append((c,
                        (cx - w / 2) * img_w, (cy - h / 2) * img_h,
                        (cx + w / 2) * img_w, (cy + h / 2) * img_h))
    return out

def iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    ua = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / ua if ua > 0 else 0.0

def match(gts, preds, thr=0.3):
    """Greedy match. Returns list of bools, one per GT box."""
    used = set()
    hit = []
    for g in gts:
        best, bi = 0.0, -1
        for i, p in enumerate(preds):
            if i in used:
                continue
            v = iou(g[1:], p[1:])
            if v > best:
                best, bi = v, i
        if best >= thr:
            used.add(bi)
            hit.append(True)
        else:
            hit.append(False)
    return hit

BINS = [0, 6, 8, 10, 12, 16, 20, 24, 32, 48, 64, 1e9]

def bin_stats(records):
    """records: list of (class_name, effective_height_px, matched)."""
    out = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        sel = [r for r in records if lo <= r[1] < hi]
        if len(sel) < 5:
            continue
        out.append({"lo": lo, "hi": (None if hi > 1e8 else hi),
                    "n": len(sel),
                    "recall": round(sum(1 for r in sel if r[2]) / len(sel), 3)})
    return out
