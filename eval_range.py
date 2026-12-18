"""Measure detection recall as a function of the object's pixel height.

The image is downscaled by a factor s before inference. That is what distance
does: the object covers fewer pixels. Every ground-truth box is then recorded
with its effective height (height in the original image x s), and matched
against the prediction at IoU >= 0.3.

Usage (PowerShell):
    python eval_range.py --weights runs/rdd_china_drone/weights/best.pt
    python eval_range.py --weights best.pt --data data/Czech/train --out czech.json
    python eval_range.py --dry-run           # tests the pipeline, no GPU, no torch
"""
import argparse, glob, json, os, sys, tempfile
from PIL import Image
from rrlib import load_labels, match, bin_stats

CLASSES = ["D00", "D10", "D20", "D40", "Repair", "Block crack"]
SCALES = [1.0, 0.75, 0.55, 0.4, 0.3, 0.22, 0.16, 0.12, 0.08]

def find_split(root):
    for cand in [("images/val", "labels/val"), ("images/test", "labels/test"),
                 ("images/train", "labels/train"), ("images", "labels")]:
        i = os.path.join(root, cand[0])
        if os.path.isdir(i) and glob.glob(os.path.join(i, "*.jpg")):
            return i, os.path.join(root, cand[1])
    sys.exit(f"no images found under {root}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default="runs/rdd_china_drone/weights/best.pt")
    ap.add_argument("--data", default="dataset")
    ap.add_argument("--out", default="range_results.json")
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--iou", type=float, default=0.3)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--max-images", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    img_dir, lbl_dir = find_split(a.data)
    images = sorted(glob.glob(os.path.join(img_dir, "*.jpg")))
    if a.max_images:
        images = images[:a.max_images]
    print(f"{len(images)} images from {img_dir}")

    if a.dry_run:
        predict = None
        print("DRY RUN: predictions are the ground truth, so recall must be 1.0 at every scale")
    else:
        from ultralytics import YOLO
        model = YOLO(a.weights)
        def predict(paths):
            res = model.predict(source=paths, imgsz=a.imgsz, conf=a.conf, verbose=False)
            out = []
            for r in res:
                b = r.boxes
                if b is None or len(b) == 0:
                    out.append([])
                else:
                    xyxy = b.xyxy.cpu().numpy(); cls = b.cls.cpu().numpy()
                    out.append([(int(c), *map(float, box)) for c, box in zip(cls, xyxy)])
            return out

    records = []
    per_scale = []
    for s in SCALES:
        tmp = tempfile.mkdtemp()
        paths, gts = [], []
        for p in images:
            with Image.open(p) as im:
                W, H = im.size
                small = im.convert("RGB").resize((max(16, int(W * s)), max(16, int(H * s))), Image.BILINEAR)
            q = os.path.join(tmp, os.path.basename(p))
            small.save(q, quality=95)
            paths.append(q)
            gts.append(load_labels(os.path.join(lbl_dir, os.path.basename(p).replace(".jpg", ".txt")), W, H))
        if a.dry_run:
            preds = [[(g[0], g[1], g[2], g[3], g[4]) for g in gg] for gg in gts]
        else:
            # predictions are in the downscaled image; map back to original pixels
            preds = [[(c, x1 / s, y1 / s, x2 / s, y2 / s) for (c, x1, y1, x2, y2) in pp]
                     for pp in predict(paths)]
        n_gt = n_hit = 0
        for gg, pp in zip(gts, preds):
            hits = match(gg, pp, a.iou)
            for g, h in zip(gg, hits):
                records.append((CLASSES[g[0]] if g[0] < len(CLASSES) else str(g[0]),
                                (g[4] - g[2]) * s, bool(h)))
                n_gt += 1; n_hit += int(h)
        recall = n_hit / n_gt if n_gt else 0.0
        per_scale.append({"scale": s, "n_gt": n_gt, "recall": round(recall, 3)})
        print(f"  scale {s:4.2f}  boxes {n_gt:5d}  recall {recall:.3f}")

    res = {"weights": a.weights, "data": a.data, "iou_threshold": a.iou,
           "conf": a.conf, "per_scale": per_scale, "per_height_bin": bin_stats(records)}
    json.dump(res, open(a.out, "w"), indent=1)
    print("\nrecall by object pixel height:")
    for b in res["per_height_bin"]:
        print(f"  {b['lo']:>3}-{str(b['hi']):>4} px  n={b['n']:5d}  recall={b['recall']}")
    print("written:", a.out)

if __name__ == "__main__":
    main()
