"""
Recognisability of road-surface defects vs the object's pixel height (RDD2022, China_Drone).
Fixed test set, fixed threshold, monotone-by-construction protocol.
"""
import glob, os, json, random, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from skimage.feature import hog
from sklearn.svm import LinearSVC
from sklearn.metrics import roc_auc_score

PATCH, MARGIN = 64, 0.75
TRAIN_H = [8, 12, 16, 24, 32, 48, 64]
TEST_H = [6, 8, 10, 12, 14, 16, 20, 24, 32, 40, 48, 64, 80]
ROOT = "/workspace/paper/data/raw/China_Drone/train"

def parse(p):
    r = ET.parse(p).getroot(); out = []
    for o in r.findall("object"):
        bb = o.find("bndbox")
        out.append((o.find("name").text, float(bb.find("xmin").text), float(bb.find("ymin").text),
                    float(bb.find("xmax").text), float(bb.find("ymax").text)))
    return out

def load():
    items = []
    for f in sorted(glob.glob(os.path.join(ROOT, "annotations/xmls/*.xml"))):
        items.append({"img": os.path.join(ROOT, "images", os.path.basename(f).replace(".xml", ".jpg")),
                      "boxes": parse(f)})
    return items

def feat(img, c, target_h, box_h):
    scale = min(max(target_h / max(box_h, 1e-6), 0.02), 4.0)
    crop = img.crop(c)
    w, h = crop.size
    crop = crop.resize((max(2, int(round(w*scale))), max(2, int(round(h*scale)))), Image.BILINEAR)
    g = np.asarray(crop.resize((PATCH, PATCH), Image.BILINEAR).convert("L"), np.float32) / 255.0
    return hog(g, orientations=9, pixels_per_cell=(8, 8), cells_per_block=(2, 2),
               block_norm="L2-Hys", feature_vector=True)

def pos_crops(items, subset, rng):
    out = []
    for i in sorted(subset):
        it = items[i]
        with Image.open(it["img"]) as _im:
            img = _im.convert("RGB"); W, H = img.size
        for (name, x1, y1, x2, y2) in it["boxes"]:
            bw, bh = x2 - x1, y2 - y1
            if bw < 3 or bh < 3: continue
            mx, my = MARGIN*bw, MARGIN*bh
            c = (max(0, int(x1-mx)), max(0, int(y1-my)), min(W, int(x2+mx)), min(H, int(y2+my)))
            if c[2]-c[0] < 6 or c[3]-c[1] < 6: continue
            out.append((it["img"], c, bh, name))
    return out

def neg_crops(items, subset, rng, per_box=2):
    out = []
    for i in sorted(subset):
        it = items[i]
        with Image.open(it["img"]) as _im:
            img = _im.convert("RGB"); W, H = img.size
        n = max(1, len(it["boxes"])*per_box)
        tries = 0
        made = 0
        while made < n and tries < n*8:
            tries += 1
            if it["boxes"]:
                _, x1, y1, x2, y2 = rng.choice(it["boxes"])
                bw, bh = x2-x1, y2-y1
                x1 = rng.uniform(0, max(1, W-bw)); y1 = rng.uniform(0, max(1, H-bh))
            else:
                bw = bh = rng.choice([20, 40, 60]); x1 = rng.uniform(0, max(1, W-bw)); y1 = rng.uniform(0, max(1, H-bh))
            mx, my = MARGIN*bw, MARGIN*bh
            c = (max(0, int(x1-mx)), max(0, int(y1-my)), min(W, int(x2+mx)), min(H, int(y2+my)))
            if c[2]-c[0] < 6 or c[3]-c[1] < 6: continue
            if any(not (c[2] < b[1] or c[0] > b[3] or c[3] < b[2] or c[1] > b[4]) for b in it["boxes"]):
                continue
            out.append((it["img"], c, bh)); made += 1
    return out

def main():
    items = load()
    idx = list(range(len(items))); random.Random(1).shuffle(idx)
    cut = int(0.75*len(idx))
    tr, te = set(idx[:cut]), set(idx[cut:])
    rng = random.Random(7)
    P_tr, N_tr = pos_crops(items, tr, rng), neg_crops(items, tr, rng, 3)
    print("train positives", len(P_tr), "negatives", len(N_tr), "test images", len(te))

    cache = {}
    def getimg(p):
        if p not in cache:
            if len(cache) > 400: cache.clear()
            cache[p] = Image.open(p).convert("RGB")
        return cache[p]

    X, y = [], []
    for (p, c, bh, _) in P_tr:
        im = getimg(p)
        for h in TRAIN_H:
            X.append(feat(im, c, h, bh)); y.append(1)
    for (p, c, bh) in N_tr:
        im = getimg(p)
        for h in TRAIN_H:
            X.append(feat(im, c, h, bh)); y.append(0)
    X = np.asarray(X); y = np.asarray(y)
    clf = LinearSVC(C=0.02, class_weight="balanced", max_iter=8000).fit(X, y)
    print("train acc", round(clf.score(X, y), 3), "features", X.shape)

    P_te, N_te = pos_crops(items, te, rng), neg_crops(items, te, rng, 3)
    print("test positives", len(P_te), "negatives", len(N_te))

    res = []
    for h in TEST_H:
        # threshold from training negatives at the same resolution (5% FPR)
        neg_tr_s = clf.decision_function(np.asarray([feat(getimg(p), c, h, bh) for (p, c, bh) in N_tr]))
        thr = float(np.quantile(neg_tr_s, 0.95))
        s_pos = clf.decision_function(np.asarray([feat(getimg(p), c, h, bh) for (p, c, bh, _) in P_te]))
        s_neg = clf.decision_function(np.asarray([feat(getimg(p), c, h, bh) for (p, c, bh) in N_te]))
        tpr = float((s_pos >= thr).mean()); fpr = float((s_neg >= thr).mean())
        per = {}
        names = np.asarray([n for (_, _, _, n) in P_te])
        for cname in ["D00", "D10", "D20", "D40", "Repair"]:
            m = names == cname
            if m.sum() >= 15: per[cname] = round(float((s_pos[m] >= thr).mean()), 3)
        res.append({"h_px": h, "tpr": round(tpr, 3), "fpr": round(fpr, 3),
                    "mean_score_pos": round(float(s_pos.mean()), 3), "per_class": per,
                    "auc": round(float(roc_auc_score(np.r_[np.ones(len(s_pos)), np.zeros(len(s_neg))],
                                                     np.r_[s_pos, s_neg])), 3)})
        print(f"  h={h:3d}  TPR={tpr:.3f} FPR={fpr:.3f} AUC={res[-1]['auc']:.3f} score={s_pos.mean():+.2f} {per}")

    json.dump({"train_pos": len(P_tr), "train_neg": len(N_tr), "test_pos": len(P_te),
               "test_neg": len(N_te), "results": res}, open("/workspace/paper/results/detection.json", "w"), indent=1)

if __name__ == "__main__":
    main()
