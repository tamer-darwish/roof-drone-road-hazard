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

Not measured yet: the convolutional detector's recognition curve. The CNN column of Table 3 in the manuscript is empty on purpose. No projected number appears anywhere in this repository or in the draft.

## Reproducing

Geometry: `python sight_distance.py` then `python sweep.py` then `python figures.py`.

Baseline detector: download the RDD2022 China_Drone subset with `python fetch_data.py`, then `python degrade_eval2.py`. CPU only, about a minute.

Simulation: install Eclipse SUMO (`pip install eclipse-sumo`), then `python run_zone3.py 5 1`. Five seeds take about two minutes on one core.

## Licence

MIT.
