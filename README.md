# Roof-mounted aerial perception for road-hazard warning

Code and measured results for a study asking how much warning time a camera carried on the roof of a car buys over the driver's own eye, and what that does to traffic at a hazard.

Authors: Alyaa Abdo Hassan, Tamer Darwish (Faculty of Technology and Education, Capital University, Egypt).

## What is in here

| File | What it is | Runnable here |
|------|------------|---------------|
| `sight_distance.py` | exact crest vertical-curve sight-distance solver, occlusion model, validation against published design tables | yes, needs numpy/scipy |
| `sweep.py` | the 63-curve sweep, writes `geometry_sweep.json` | yes |
| `figures.py` | the geometry figure | yes |
| `geometry.json`, `geometry_sweep.json` | measured geometry results | data |
| `fig1_geometry.png` | sight distance vs sensor height, warning-time gain, occlusion | figure |
| `degrade_eval2.py`, `fast_eval.py` | baseline detector protocol: recognition against object pixel height on RDD2022 China_Drone | yes, CPU only |
| `detection.json` | baseline results | data |
| `run_zone3.py` | SUMO hazard-zone scenario, two-tier distance query, paired seeds | yes, needs SUMO |
| `sumo_zone3.json` | simulation results, 5 seeds, sensitivity band | data |
| `train_cnn.py`, `eval_range.py`, `fetch_data.py`, `convert_to_yolo.py`, `rrlib.py`, `test_rrlib.py` | the GPU training and evaluation package for the CNN run | on a CUDA machine |
| `TRAINING_README.md` | step-by-step instructions for the CNN run on Windows | text |
| `manuscript_final.md` | the manuscript, with measured results, figures and tables | text |
| `range_china.json` | detector recall by image scale and by object pixel height, RDD2022 China_Drone, 481 held-out images | data |
| `references_verified.txt` | the reference list, each entry checked against OpenAlex | text |

## What is measured and what is not

Measured: the geometry results, the baseline detector results, the simulation results over five seeds.

Measured: the geometry results, the baseline detector results, the end-to-end detector's recall against object pixel height (`range_china.json`, and Table 3 in the manuscript), and the simulation results over five seeds.

The detector curve is measured, not projected: `range_china.json` holds this run's recall at nine image scales and its recall pooled by object pixel height, and the numbers in the manuscript are those values.

## Reproducing

Geometry: `python sight_distance.py` then `python sweep.py` then `python figures.py`.

Baseline detector: download the RDD2022 China_Drone subset with `python fetch_data.py`, then `python degrade_eval2.py`. CPU only, about a minute.

Simulation: install Eclipse SUMO (`pip install eclipse-sumo`), then `python run_zone3.py 5 1`. Five seeds take about two minutes on one core.

CNN training (Colab): the whole run, from a fresh Colab runtime:

```
!git clone -q https://github.com/tamer-darwish/roof-drone-road-hazard.git work && cd work && pip -q install ultralytics remotezip && python fetch_data.py && python convert_to_yolo.py --src data/China_Drone/train --out dataset && nvidia-smi --query-gpu=name,memory.total --format=csv && python train_cnn.py --data dataset/data.yaml --epochs 40
```

It needs a CUDA GPU (a free Colab GPU runtime is enough; the `nvidia-smi` call prints which one you got). It writes the trained detector and its training metrics to `work/runs/rdd_china_drone/`, with the weights at `work/runs/rdd_china_drone/weights/best.pt`, and prints the next command, `python eval_range.py --weights runs/rdd_china_drone/weights/best.pt` (add `--out range_china.json` to write the file held here), which turns the trained detector into the recall-versus-object-size table.

## Licence

MIT.
