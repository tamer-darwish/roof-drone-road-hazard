# Roof-drone road hazard paper: the detection experiment

This folder trains a small object detector on public road-damage images and then
measures how far away a defect can be detected, as a function of how many pixels
it covers. Those numbers go straight into Section 5 of the paper.

You do not need Linux. Everything below runs in PowerShell on Windows.

---

## 0. What you need

- Windows 10 or 11, about 5 GB of free disk space, and a working internet connection.
- Python 3.10, 3.11 or 3.12 from https://www.python.org/downloads/windows/
  During installation tick **"Add python.exe to PATH"**. This matters.
- Your laptop GPU. A 4 GB card (RTX 3050) is enough; the scripts choose settings to fit it.

Open **PowerShell** (Start menu, type "powershell") and go to this folder:

    cd C:\path\to\this\folder

Every command below is typed there, one at a time.

---

## 1. Check the GPU before anything else

    python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"

If you get an error, install PyTorch first (next step) and run it again.

## 2. Install the software

    python -m pip install --upgrade pip
    pip install torch --index-url https://download.pytorch.org/whl/cu121
    pip install ultralytics remotezip pillow

Then check again:

    python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"

It must print **True** and your GPU name. If it prints False, stop and tell me;
training on the CPU would take days.

## 3. Download the data (about 160 MB, not 13 GB)

    python fetch_data.py

This pulls only the drone subset of RDD2022 out of the big archive, using HTTP
range requests, and unpacks it into `data\China_Drone\`.
Add `--all` if you also want the Czech set for the cross-country test (250 MB more).

## 4. Convert the labels to the format the trainer expects

    python convert_to_yolo.py --src data\China_Drone\train --out dataset

You should see: `images: 2401  boxes: 3840  train/val split at 1920`.

## 5. Train

    python train_cnn.py --data dataset\data.yaml

The script prints your VRAM and picks the image size and batch size itself:

| VRAM | image size | batch |
|------|-----------|-------|
| under 3.5 GB | 320 | 4 |
| 3.5-4.5 GB | 416 | 4 |
| 4.5-6.5 GB | 512 | 8 |
| 6.5-8.5 GB | 640 | 8 |
| more | 640 | 16 |

80 epochs. On a 4 GB RTX 3050 expect roughly 1 to 3 hours; that is an estimate,
not a promise. Leave the laptop plugged in and set Windows to not sleep.

**If it stops with "CUDA out of memory":**

    python train_cnn.py --data dataset\data.yaml --imgsz 320 --batch 4

That is not a failure, it is a smaller setting. Tell me if it happens.

When it finishes it prints the path to `runs\rdd_china_drone\weights\best.pt`.

## 6. Measure the detection range

    python eval_range.py --weights runs\rdd_china_drone\weights\best.pt --out range_china.json

It shrinks each test image step by step (scale 1.0 down to 0.08) and records,
for every annotated defect, whether it was still detected and how many pixels
tall it was. The result is a recall curve against object pixel height.

For the cross-country test (only if you ran `fetch_data.py --all`):

    python eval_range.py --weights runs\rdd_china_drone\weights\best.pt --data data\Czech\train --out range_czech.json

## 7. What to send back

Just these files:

- `range_china.json`
- `range_czech.json` (if you ran it)
- `runs\rdd_china_drone\results.png`

Nothing else is needed.

---

## What the scripts are, in one line each

| File | What it does |
|------|--------------|
| `fetch_data.py` | downloads only the needed RDD2022 country archives |
| `convert_to_yolo.py` | converts the annotations to the trainer's format, same 80/20 split as the baseline |
| `train_cnn.py` | checks the GPU, picks settings that fit the VRAM, trains |
| `eval_range.py` | measures recall against object pixel height, including the Czech test |
| `rrlib.py` | small helper functions (label reading, IoU, matching, binning) |
| `test_rrlib.py` | self-test for those helpers, runs without a GPU: `python test_rrlib.py` |

## Troubleshooting

- **`python` is not recognised**: Python was installed without "Add to PATH". Reinstall and tick the box.
- **`torch.cuda.is_available()` is False**: you installed the CPU build. Run the `pip install torch --index-url ...` line again.
- **Download is slow or stops**: run `python fetch_data.py` again; it skips what is already on disk.
- **`CUDA out of memory`**: use `--imgsz 320 --batch 4`.
- **Training seems stuck at 0%**: give it a minute; the first epoch includes dataset caching.
