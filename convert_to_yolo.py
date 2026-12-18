"""Convert RDD2022 Pascal-VOC annotations to YOLO format.

Usage:
  python convert_to_yolo.py --src <folder with images/ and annotations/xmls/> --out dataset

Creates dataset/images/{train,val}, dataset/labels/{train,val} and dataset/data.yaml
Split is 80/20 by image, fixed seed, so the same images are used as in the
baseline HOG experiment.
"""
import argparse, glob, os, random, shutil, xml.etree.ElementTree as ET

CLASSES = ["D00", "D10", "D20", "D40", "Repair", "Block crack"]

def convert(src, out, seed=1, val_frac=0.2):
    xmls = sorted(glob.glob(os.path.join(src, "annotations", "xmls", "*.xml")))
    if not xmls:
        xmls = sorted(glob.glob(os.path.join(src, "annotations", "*.xml")))
    imgs_dir = os.path.join(src, "images")
    idx = list(range(len(xmls)))
    random.Random(seed).shuffle(idx)
    cut = int((1 - val_frac) * len(idx))
    for split in ("train", "val"):
        os.makedirs(os.path.join(out, "images", split), exist_ok=True)
        os.makedirs(os.path.join(out, "labels", split), exist_ok=True)
    n_box = 0
    for k, i in enumerate(idx):
        xml = xmls[i]
        split = "train" if k < cut else "val"
        img = os.path.join(imgs_dir, os.path.basename(xml).replace(".xml", ".jpg"))
        if not os.path.exists(img):
            continue
        r = ET.parse(xml).getroot()
        W = float(r.find("size/width").text); H = float(r.find("size/height").text)
        lines = []
        for o in r.findall("object"):
            name = o.find("name").text
            if name not in CLASSES:
                continue
            bb = o.find("bndbox")
            x1, y1 = float(bb.find("xmin").text), float(bb.find("ymin").text)
            x2, y2 = float(bb.find("xmax").text), float(bb.find("ymax").text)
            cx, cy = (x1 + x2) / 2 / W, (y1 + y2) / 2 / H
            w, h = (x2 - x1) / W, (y2 - y1) / H
            lines.append(f"{CLASSES.index(name)} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
            n_box += 1
        shutil.copy(img, os.path.join(out, "images", split, os.path.basename(img)))
        with open(os.path.join(out, "labels", split, os.path.basename(img).replace(".jpg", ".txt")), "w") as f:
            f.write("\n".join(lines))
    with open(os.path.join(out, "data.yaml"), "w") as f:
        f.write(f"path: {os.path.abspath(out)}\ntrain: images/train\nval: images/val\n")
        f.write("names:\n" + "".join(f"  {i}: {c}\n" for i, c in enumerate(CLASSES)))
    print(f"images: {len(xmls)}  boxes: {n_box}  train/val split at {cut}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", default="dataset")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    convert(a.src, a.out, a.seed)
