"""Train a nano-scale detector on the RDD2022 China_Drone subset.

Checks the GPU first and picks image size and batch size from the VRAM, so a
4 GB laptop GPU works instead of crashing at epoch 3.

Usage (PowerShell):
    python train_cnn.py --data dataset/data.yaml
"""
import argparse, shutil, sys

def check_gpu():
    try:
        import torch
    except ImportError:
        sys.exit("PyTorch is missing. Run:  pip install ultralytics")
    if not torch.cuda.is_available():
        sys.exit("torch.cuda.is_available() is False. Install the CUDA build of PyTorch:\n"
                 "  pip install torch --index-url https://download.pytorch.org/whl/cu121\n"
                 "  pip install ultralytics\n"
                 "then run this script again.")
    p = torch.cuda.get_device_properties(0)
    vram = p.total_memory / 1e9
    print(f"GPU: {p.name}   VRAM: {vram:.1f} GB   CUDA: {torch.version.cuda}")
    return vram

def pick(vram):
    """(imgsz, batch) that fits the card with room for the optimiser."""
    if vram < 3.5:
        return 320, 4
    if vram < 4.5:
        return 416, 4
    if vram < 6.5:
        return 512, 8
    if vram < 8.5:
        return 640, 8
    return 640, 16

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="dataset/data.yaml")
    ap.add_argument("--model", default="yolov8n.pt")
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--imgsz", type=int, default=0, help="0 = choose from VRAM")
    ap.add_argument("--batch", type=int, default=0, help="0 = choose from VRAM")
    ap.add_argument("--name", default="rdd_china_drone")
    a = ap.parse_args()

    vram = check_gpu()
    imgsz, batch = pick(vram)
    if a.imgsz:
        imgsz = a.imgsz
    if a.batch:
        batch = a.batch
    print(f"training at imgsz={imgsz}, batch={batch}, epochs={a.epochs}")
    print("If CUDA runs out of memory: add --imgsz 320 --batch 4")

    from ultralytics import YOLO
    model = YOLO(a.model)
    model.train(data=a.data, epochs=a.epochs, imgsz=imgsz, batch=batch, device=0,
                workers=2, seed=1, deterministic=True, patience=20,
                project="runs", name=a.name, exist_ok=True, amp=True, plots=True)

    best = f"runs/{a.name}/weights/best.pt"
    print("\ntraining finished.")
    print("best weights:", best)
    print("next command:  python eval_range.py --weights", best)

if __name__ == "__main__":
    main()
