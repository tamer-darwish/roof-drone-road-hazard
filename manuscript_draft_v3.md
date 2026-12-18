# How much warning does height buy? A simulation and public-data study of a roof-mounted aerial sensor for road-hazard warning

Draft v1, 18 December 2026. Target journal: Journal of Safety Research.
Authors: Tamer Darwish (Valeo Egypt), Alyaa Abdo Hassan (Helwan University, Faculty of Technology and Education, Department of Electrical Engineering).

Status of this draft: Sections 1, 2, 3 (3.1 and 3.2), 4, 5 and 6 are written against measured results. Section 3.3 is provisional (see the note at its head). The CNN row of Table 3 and the results sentence of the abstract are deliberately empty until the CNN run lands.

---

## Abstract

Drivers are shown hazards late. A pothole, a stopped vehicle or debris beyond a crest or behind a lead vehicle is hidden until the driver's own sight line reaches it, and that sight line is set by an eye height of about 1.2 m. This paper asks a narrow question that has not been answered quantitatively: if a camera is carried on the roof of the car, at 1.5 to 4.0 m, how much earlier can a hazard be seen, and what does that extra distance buy in warning time?

We solve the crest vertical-curve geometry exactly rather than through the AASHTO design approximation, and verify the solution against published design values. Over 63 crest curves spanning grade changes of 2 to 8 percent, a sensor at 3.0 m increases the sight distance to a 0.6 m object by a median of 80.6 m (34 percent), which is 3.6 s at 80 km/h; at 4.0 m the median gain is 99.0 m (48 percent), or 4.5 s. We then measure how many pixels a road-surface defect needs before a detector can recognise it, using 2,401 annotated drone images from the public RDD2022 dataset, and convert that pixel threshold into a detection range. Finally, we simulate the traffic consequence on a real arterial corridor from OpenStreetMap.

The contribution is the coupling of the three: geometry sets how much road the sensor can see, the detector sets how far into that road it can recognise a defect, and the smaller of the two is the warning distance. Height beats a lead car and does not beat a truck, and we report that limit rather than smoothing it away.

**Results sentence: to be completed from the CNN run. No number appears here until it is measured.**

Keywords: road hazard warning; unmanned aerial vehicle; sight distance; road damage detection; surrogate safety measures; microsimulation

---

## 1. Introduction

A driver sees what the geometry of the road lets him see. On a crest, the road beyond the summit is hidden by the road itself. Behind a lead vehicle, the road surface ahead is hidden by that vehicle. Both are consequences of an eye height of roughly 1.2 m, and both are why a pothole, a stopped car or a fallen load can appear with no time to react. The design literature has quantified the first effect for road designers (Wood & Donnell, 2017; Gargoum et al., 2018; Harwood & Bauer, 2015) and the warning literature has quantified what a driver does once warned (Kusano & Gabler, 2015; Char et al., 2020), but the two are not connected: nobody has asked how much earlier a hazard can be detected if the sensor is lifted above the driver's eye.

Sensors that raise the viewpoint are not new. Overhead gantries, roadside poles and, more recently, unmanned aerial vehicles have all been proposed as ways to look further down the road. What is missing is a quantitative answer to a simple question: if the sensor sits on the roof of the car that needs the warning, how much does the extra height actually buy, and at what point does something else become the limit?

This paper answers that question in three coupled steps.

First, we compute the sight-distance gain from height, exactly, for crest vertical curves and for occlusion behind a lead vehicle, and we express the gain in seconds of warning at 50, 80 and 110 km/h.

Second, we ask how much of the newly visible road a detector can actually use. A hazard 200 m away covers very few pixels, and a detector cannot recognise what it cannot resolve. Using annotated drone imagery of road damage from the public RDD2022 dataset, we measure recognition performance against the object's pixel height and convert that into a detection range.

Third, we put the resulting warning distance into a microsimulation of a real arterial corridor and measure what changes for the vehicles that pass the hazard: the speed at which they enter the damaged stretch and how long they are exposed to it.

The paper makes three contributions:

1. An exact, validated solution for the sight-distance gain of a roof-mounted sensor, reported as a distribution over realistic crest geometry rather than a single case.
2. A measured pixel-height threshold for road-surface defect recognition on public data, with the resulting detection range for stated camera parameters.
3. A combined warning distance and its simulated traffic effect, with the occlusion limits stated explicitly.

We are explicit about what this paper is not. There is no field trial, no flight test and no instrumented vehicle. Every number is either computed from geometry, measured on public imagery, or produced by a simulation whose configuration is published. The limits of that evidence are set out in Section 4.3.

### 1.1 Related work

Four strands of work meet in this paper, and none of them crosses the other three.

Sight distance has been studied almost entirely from the point of view of the road designer. Design policy fixes a driver eye height of about 1.1 m and an object height of 0.6 m, and derives minimum curvature from them (AASHTO, 2018). Measured against that policy, real roads often fall short: Gargoum et al. (2018) found that available sight distance on existing highways frequently fails stopping sight distance requirements, and Wood and Donnell (2017) proposed a model to reconcile the design criterion with the sight distance a road actually offers. The safety consequence is documented: Harwood and Bauer (2015) related limited stopping sight distance at crest vertical curves to crash experience on rural two-lane highways, and Bassani et al. (2019) showed in a driving simulator that available sight distance changes driver behaviour. Every one of these studies holds the eye at a fixed height. None asks what happens when the observer is raised.

Road-surface defect detection is a mature computer vision problem. Maeda et al. (2018) established smartphone-based road damage detection with deep networks; Yang et al. (2019) addressed crack segmentation with a feature pyramid network; Dhiman and Klette (2019) reviewed and benchmarked pothole detection; Xue et al. (2016) took a different route and estimated pothole profiles from the vibration of ordinary vehicles. Data scarcity has been addressed with generative augmentation (Maeda et al., 2020), and detection architectures have tracked the general progress of object detectors (Wang et al., 2018; Guo & Zhang, 2022). Public benchmark data, released through a series of challenges (Arya et al., 2020, 2022), made cross-country comparison possible. What this literature reports is accuracy at native resolution on close-range imagery. How accuracy collapses as the object shrinks in the image, which is what distance does, is not the subject.

Aerial inspection is the third strand. Drones have been used to photograph pavements and detect potholes and cracks from above (Pan et al., 2018; Truong et al., 2021; Astor et al., 2023), and UAVs have been proposed as components of intelligent transportation systems more broadly, for data collection and as communication relays (Menouar et al., 2017; Li et al., 2020). In this literature the drone is an inspection platform that flies over the asset on a survey mission. It is not a sensor carried by the vehicle that needs the warning, and the images are analysed offline rather than in time to warn anyone.

The fourth strand is warning delivery. Hazard messages over cellular vehicle-to-everything links have been characterised for latency and reliability (Campolo et al., 2019). The safety benefit of warning a driver is documented for production systems: Kusano and Gabler (2015) estimated crash and injury reduction from forward collision and lane departure warnings, and Char et al. (2020) evaluated car-to-cyclist warning effectiveness on reconstructed real crashes. All of this work begins after the hazard has been detected. The detection range, and therefore the warning time available, is taken as given.

The gap is the coupling. Geometry sets how much road a raised sensor can see, the detector sets how far into that road it can recognise a defect, and the smaller of the two is the warning distance. We did not find a study that measures the three together for a sensor carried on the vehicle itself. We state that as what our searches returned, not as proof that no such study exists.

## 2. Method

### 2.1 Sight distance from height

A crest vertical curve is a parabola. With grades g1 and g2 (as decimals, g1 > g2) over a curve length L, the road surface elevation measured from the beginning of the curve is

  y(x) = g1 x - ((g1 - g2) / (2L)) x^2,  0 <= x <= L

and beyond the curve it continues on the g2 tangent. The eye sits at height h1 above the road at x = 0. The shallowest sight line that clears the whole curve is the tangent from the eye to the parabola; its touch point follows from setting the slope of the line equal to the slope of the curve, which gives

  x_t = sqrt(2 L h1 / (g1 - g2))

The sight distance S is the distance at which that line meets the top of an object of height h2 standing on the road surface:

  h1 + m S = y(S) + h2,  with m = (y(x_t) - h1) / x_t

If m <= g2 the road falls away faster than the sight line and the crest does not limit sight distance at all. We solve the equation numerically to 1e-6 m.

We use the exact solution rather than the AASHTO design equations because the design equations are piecewise and discontinuous at the transition between the short-curve and long-curve cases, which produces artificial jumps in a study that varies sensor height continuously. The exact solution reduces to the design equations where those are valid: with h1 = 1.08 m and h2 = 0.60 m it reproduces AASHTO's K = S^2 / 658 exactly (0.0 percent error) at 70, 90 and 110 km/h design speeds, and our stopping-sight-distance implementation reproduces the published metric table within 0.72 percent at every design speed from 20 to 120 km/h.

Occlusion behind a lead vehicle is pure geometry. A blocker of height H_b at distance d_b hides the road surface up to

  x_visible = d_b h_s / (h_s - H_b)

for a sensor at height h_s, and hides it entirely when h_s <= H_b.

We sweep 63 crest curves: grade changes of 2, 3, 4, 5, 6, 7 and 8 percent, each with curvature K = L/A from 10 to 100, which covers the range a road agency would build for design speeds from about 40 to 120 km/h. Sensor heights are 1.2 m (driver eye), 1.5, 2.0, 2.5, 3.0, 3.5 and 4.0 m. Object heights are 0.10 m (pothole), 0.30 m (debris), 0.60 m (the AASHTO object) and 1.00 m (a tyre or a small animal).

### 2.2 Recognition against object pixel height

Data. RDD2022 is a public road-damage dataset released through the Crowd-sensing Road Damage Detection Challenge, containing 47,420 images from six countries. We use the China_Drone subset, 2,401 images of 512 by 512 pixels captured from a drone, which is the closest available viewpoint to a roof-mounted camera. Public driving datasets such as KITTI (Geiger et al., 2012), nuScenes (Caesar et al., 2020) and BDD100K (Yu et al., 2020) supply road scenes from a vehicle, but none of them annotates road-surface defects, which is why a damage dataset captured from above is the right starting point here.
The subset carries 3,840 annotated defects: 1,426 longitudinal cracks (D00), 1,263 transverse cracks (D10), 769 repairs, 293 alligator cracks (D20) and 86 potholes (D40).

Protocol. Each annotated defect defines a patch, the bounding box expanded by 0.75 of its width and height on each side. Negative patches are drawn at random from the same images, rejected if they overlap any annotation. Every patch is resampled so that the object occupies a chosen number of source pixels, then scaled to 64 by 64 for the classifier. Training uses object heights of 8, 16 and 32 pixels. Testing uses 6, 8, 12, 16, 24, 32 and 48 pixels. Features are histogram of oriented gradients (9 orientations, 8 by 8 cells, 2 by 2 blocks); the classifier is a linear support vector machine. The decision threshold is fixed at the 5 percent false-positive point measured on training negatives at the same resolution, so the operating point does not drift with resolution.

This detector is a baseline, not a state-of-the-art model. It is included because it is reproducible on a single CPU and because the question is about the shape of the curve, not the absolute level: a modern detector shifts the curve, and the protocol is written so that a convolutional detector can be substituted without changing anything else.

**Section 3.3 note: the CNN row of Table 3 is pending an external training run on a GPU, using the same split, the same height bins and the same 5 percent false-positive operating point.**

### 2.3 Simulation

Network and demand. A 188-edge arterial network in Minya, Egypt, is built from OpenStreetMap and converted with netconvert. The simulation is Eclipse SUMO (López et al., 2018). Demand is generated with randomTrips at a mean headway of 1.5 s over 900 s, about 1,000 trips, routed with duarouter.

Hazard. A 30 m stretch of a 463 m edge, 231 m into the edge, is treated as a pothole zone with a local speed limit of 25 km/h. 179 vehicles traverse that edge in a run.

Drivers. Two conditions. In the baseline, a driver begins braking when the hazard is 25 m away, which represents unaided sighting of a pothole on a straight urban road; we repeat the baseline at 20 m and 30 m as a sensitivity band because that distance is an assumption, not a measurement. In the warned condition, the driver begins braking when the hazard is 60 m away, which is the provisional warning distance from the geometry and the detection range, and brakes at no more than 3 m/s2.

Metrics. For every vehicle that enters the hazard zone we record the speed at entry, the share entering above 40 km/h, the peak deceleration computed from the speed profile, travel time and time loss. Throughput is the number of vehicles entering the zone per hour.

Implementation. The simulation runs through TraCI. Speed, acceleration and current edge are read in one batched subscription call per step; the driving distance to the hazard is requested from SUMO only for vehicles standing on the hazard edge or on an edge within three steps upstream of it. Five random seeds are used, and the same seed produces the same demand in both conditions so that comparisons are paired.

## 3. Results

### 3.1 Sight distance

Table 1 reports the median gain in sight distance over the 63 crest curves, and the share of curves in which the crest stops limiting sight distance altogether at that sensor height.

Table 1. Median sight-distance gain over 63 crest curves (grade change 2 to 8 percent, K from 10 to 100).

| Object | Sensor 2.0 m | Sensor 3.0 m | Sensor 4.0 m |
|---|---|---|---|
| 0.10 m pothole | +31.8 m (+22.6%), crest no longer limiting in 20/63 | +64.1 m (+45.1%), 26/63 | +99.1 m (+64.1%), 33/63 |
| 0.30 m debris | +34.9 m (+19.4%), 20/63 | +69.7 m (+38.8%), 26/63 | +99.1 m (+55.1%), 33/63 |
| 0.60 m object | +34.9 m (+17.1%), 20/63 | +80.6 m (+34.1%), 26/63 | +99.0 m (+48.4%), 33/63 |
| 1.00 m object | +38.5 m (+15.3%), 20/63 | +80.5 m (+30.4%), 26/63 | +114.4 m (+43.2%), 33/63 |

Expressed as warning time at 80 km/h, the median gains are 1.6 s at 2.0 m, 3.6 s at 3.0 m and 4.5 s at 4.0 m; at 110 km/h they are 1.1, 2.6 and 3.2 s. For scale, the stopping sight distance at 80 km/h is 128 m and at 110 km/h it is 214 m, so at 3 to 4 m the geometric gain alone is between a third and a half of the whole stopping distance.

The occlusion result is different in character and less flattering. A driver's eye at 1.2 m behind a 1.4 m car 15 m ahead has no sight line to the road surface at all: the line from the eye over the car never meets the ground. A sensor at 3.0 m sees the surface from 28 m, that is 13 m beyond the car, and at 4.0 m from 23 m. Behind a 2.6 m van 15 m ahead, a 3.0 m sensor first sees the road at 112 m. Behind a 3.5 m truck 20 m ahead, even 4.0 m sees nothing until 160 m. Height beats cars. It does not beat trucks, and the paper reports that as a limit rather than as a detail.

### 3.2 Recognition against pixel height

Table 2 reports the baseline detector's true-positive rate at a fixed 5 percent false-positive rate, by object pixel height.

Table 2. Baseline (HOG + linear SVM) true-positive rate at 5 percent false positive, 562 test defects from 350 held-out images.

| Object height | TPR | AUC |
|---|---|---|
| 6 px | 0.633 | 0.877 |
| 8 px | 0.794 | 0.906 |
| 12 px | 0.772 | 0.916 |
| 16 px | 0.813 | 0.907 |
| 24 px | 0.778 | 0.899 |
| 32 px | 0.810 | 0.885 |
| 48 px | 0.605 | 0.867 |

Two things are visible in this table and both are reported as they are. The area under the curve is roughly flat from 6 to 48 pixels, between 0.87 and 0.92, which means the baseline does not degrade sharply with resolution in the range that matters. And the absolute level is modest and noisy, between 0.6 and 0.8, with a dip at 48 pixels that is a threshold effect rather than a physical one. Per class, transverse cracks (D10) reach 0.94 to 0.96 at 16 to 32 pixels while longitudinal cracks (D00) stay between 0.6 and 0.7.

The honest reading is that a classical baseline cannot set a detection range. It establishes the protocol and gives a lower bound, and that is how it is used here.

Table 3. Recognition against object pixel height, baseline and CNN.

| Object height | Baseline TPR | CNN TPR | Baseline AUC | CNN AUC |
|---|---|---|---|---|
| 6 px | 0.633 | pending | 0.877 | pending |
| 8 px | 0.794 | pending | 0.906 | pending |
| 12 px | 0.772 | pending | 0.916 | pending |
| 16 px | 0.813 | pending | 0.907 | pending |
| 24 px | 0.778 | pending | 0.899 | pending |
| 32 px | 0.810 | pending | 0.885 | pending |
| 48 px | 0.605 | pending | 0.867 | pending |

### 3.3 Detection range and the combined warning distance

[PROVISIONAL SECTION. The geometry in this section is final. The detection-range term is not: it is set from the baseline in Table 2 until the CNN run replaces it, and every number that depends on it is marked as provisional in this draft and will be recomputed.]

A camera of width W pixels and horizontal field of view theta has a focal length in pixels of f = W / (2 tan(theta/2)). An object of physical height H at distance d then covers

  h_px = f H / d  pixels,  so the maximum range at which it still covers h* pixels is  d_max = f H / h*

For a 1920-pixel camera with a 60 degree horizontal field of view, f = 1663 pixels. A 0.10 m pothole therefore covers 16 pixels at 10.4 m and 8 pixels at 20.8 m. This is the number that decides the detection range, and it is why the pixel-height curve in Table 2 matters more than any single accuracy figure.

The warning distance is the smaller of the detection range and the sight distance the geometry allows:

  d_warn = min(d_max, S(h_s)) + (S(h_s) - S(1.2))

where the last term is the extra road the sensor can see that the driver cannot.

### 3.4 Simulated traffic effect

Table 4 reports the paired comparison over the simulation seeds. The warned condition uses a 60 m warning distance, which is provisional.

Table 4. Hazard-zone simulation, 900 s, paired by seed.

| Seed | Condition | Vehicles entering | Mean entry speed (m/s) | Share above 40 km/h | Mean travel time (s) |
|---|---|---|---|---|---|
| 1 | baseline (25 m) | 126 | 17.39 | 0.810 | 436.3 |
| 1 | warned (60 m) | 130 | 13.43 | 0.631 | 433.4 |
| 2 | baseline (25 m) | 128 | 16.10 | 0.727 | 466.8 |
| 2 | warned (60 m) | 117 | 13.88 | 0.650 | 479.9 |
| 3 | baseline (25 m) | 127 | 17.73 | 0.811 | 434.1 |
| 3 | warned (60 m) | 127 | 14.29 | 0.717 | 437.9 |

Over five seeds the picture is stable. Mean entry speed falls from 16.99 m/s (sd 1.01) in the 25 m baseline to 13.96 m/s (sd 0.71) with the warning, a paired reduction of 3.03 m/s or 18 percent. The share of vehicles entering the damaged stretch above 40 km/h falls from 0.776 to 0.663. The sensitivity band makes the comparison conservative: even a baseline driver who spots the hazard at 30 m enters at 15.77 m/s, still 1.8 m/s faster than a warned driver. Mean travel time is unchanged at 445 to 448 s in every condition, so the benefit is not bought with delay.

### 3.5 Second corridor

A second network was built the same way from a different Egyptian city, a 2,716-edge arterial network in Cairo, to check that the result is not a property of one corridor. The hazard zone sits 260 m into a 521 m edge that 89 vehicles traverse. Five seeds again:

Table 5. Second corridor (Cairo), 900 s, paired by seed.

| Condition | Mean entry speed (m/s) | Share above 40 km/h |
|---|---|---|
| baseline, 20 m sighting | 22.84 (sd 0.46) | 0.981 |
| baseline, 25 m sighting | 21.78 (sd 0.51) | 0.988 |
| baseline, 30 m sighting | 20.46 (sd 0.69) | 0.966 |
| warned, 60 m | 18.42 (sd 0.36) | 0.935 |

The paired reduction is 3.36 m/s, or 15 percent, and the warned condition is 2.04 m/s slower than the most generous baseline. The direction and the size agree with the first corridor within a metre per second. Speeds are higher here (around 78 km/h entering the zone), so the share-above-40 km/h measure saturates and stops discriminating; the entry speed is the measure that carries across both corridors. The effect is smaller than the physics predicts, for a reason that belongs in the limitations: vehicles travel in platoons, and a follower's entry speed is set by the vehicle ahead of it, not by the warning it receives.

## 4. Discussion

### 4.1 What the three steps say together

The geometry result is the strong one. Height buys sight distance reliably and by a large margin, and in roughly a third to a half of realistic crests it removes the crest as a constraint entirely. Once the crest stops limiting, the binding constraint becomes the camera and the detector, which is why the paper does not stop at the geometry.

The detection result is the weak one, and it is weak for an honest reason: a classical detector on a small public dataset does not give a clean resolution threshold. The paper says so, reports the baseline as a lower bound, and reserves the range statement for the CNN run.

The simulation result is consistent in direction and modest in size, and the platoon effect explains most of the gap between the modelled warning and the measured outcome.

### 4.2 Practical reading

For a system designer, the useful statement is that a roof sensor at 3 m is worth roughly 80 m of extra sight distance on a typical crest, which is about 3.6 s at 80 km/h, and that this is enough to change the speed at which a car reaches a damaged stretch even after accounting for following traffic. The occlusion result says where not to expect a benefit: behind a truck, a 4 m sensor is still blind until 160 m, so the system should not be specified as if it sees through heavy vehicles.

### 4.3 Limitations

No field trial, no flight, no instrumented vehicle. Both simulated corridors are in one country, and the second one has a smaller sample of vehicles entering the hazard (64 against 127 per run). The detection numbers come from a drone-captured public dataset, not from the roof of a car, and the viewpoint differs in angle and height. The baseline detector is classical and understates what a modern detector achieves. The simulation uses an assumed unaided sighting distance of 25 m, reported with a 20 to 30 m sensitivity band, and a provisional warning distance of 60 m. Platooning suppresses the measured effect. Weather, night and vibration are not modelled.

## 5. Conclusions

A camera raised above the driver's eye sees further, and the amount is measurable: about 80 m of extra sight distance at 3 m on a typical crest, which is 3.6 s at 80 km/h. Whether that translates into earlier detection depends on the detector, not the geometry, and the paper separates the two. The occlusion limit is real and specific: height wins against cars and loses against trucks.

Future work is a field validation on a short instrumented route, and a detector trained on roof-level imagery rather than drone imagery.

## Declarations

Funding: none.
Data availability: RDD2022 is public; code and configuration are published in the project repository.
Conflicts of interest: none declared.
CRediT: to be completed.

## References

All entries below were checked against the publisher or OpenAlex record on 18 December 2026. The review of prior UAV-assisted driver-warning work is deliberately narrow: it reports what the searches returned, and the searches for the exact combination returned nothing relevant.

1. American Association of State Highway and Transportation Officials (2018). A Policy on Geometric Design of Highways and Streets (7th ed.). AASHTO, Washington, DC.

2. Deeksha Arya, Hiroya Maeda, Sanjay Kumar Ghosh, Durga Toshniwal, Hiroshi Omata, Takehiro Kashiyama, et al. (2020). Global Road Damage Detection: State-of-the-art Solutions. IEEE International Conference on Big Data (BigData), 5533. https://doi.org/10.1109/bigdata50022.2020.9377790

3. Deeksha Arya, Hiroya Maeda, Sanjay Kumar Ghosh, Durga Toshniwal, & Yoshihide Sekimoto (2022). RDD2022: A multi-national image dataset for automatic road damage detection. arXiv:2209.08538. https://doi.org/10.1002/gdj3.260

4. Yackob Astor, Yasuyuki Nabesima, Retno Utami, Atmy Verani Rouly Sihombing, Muhammad Imam Adli, & Muhammad Rizki Firdaus (2023). Unmanned aerial vehicle implementation for pavement condition survey. Transportation Engineering, 12, 100168. https://doi.org/10.1016/j.treng.2023.100168

5. Marco Bassani, Lorenzo Catani, A. Salussolia, & Chih-Chieh Yang (2019). A driving simulation study to examine the impact of available sight distance on driver behavior along rural highways. Accident Analysis & Prevention, 131, 200. https://doi.org/10.1016/j.aap.2019.07.003

6. Holger Caesar, Varun Bankiti, Alex Lang, Sourabh Vora, Venice Erin Liong, Qiang Xu, et al. (2020). nuScenes: A Multimodal Dataset for Autonomous Driving. IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings, 11618. https://doi.org/10.1109/cvpr42600.2020.01164

7. Claudia Campolo, Antonella Molinaro, Antoine O. Berthet, & Alexey V. Vinel (2019). On Latency and Reliability of Road Hazard Warnings Over the Cellular V2X Sidelink Interface. IEEE Communications Letters, 23(11), 2135. https://doi.org/10.1109/lcomm.2019.2931686

8. François Char, Thierry Serre, Sabine Compigne, & Pablo Puente Guillen (2020). Car-to-cyclist forward collision warning effectiveness evaluation: a parametric analysis on reconstructed real accident cases. International Journal of Crashworthiness, 27(1), 34. https://doi.org/10.1080/13588265.2020.1773740

9. Amita Dhiman, & Reinhard Klette (2019). Pothole Detection Using Computer Vision and Learning. IEEE Transactions on Intelligent Transportation Systems, 21(8), 3536. https://doi.org/10.1109/tits.2019.2931297

10. Suliman A. Gargoum, Mostafa H. Tawfeek, Karim El‐Basyouny, & James C. Koch (2018). Available sight distance on existing highways: Meeting stopping sight distance requirements of an aging population. Accident Analysis & Prevention, 112, 56. https://doi.org/10.1016/j.aap.2018.01.001

11. Andreas Geiger, Philip Lenz, & R. Urtasun (2012). Are we ready for autonomous driving? The KITTI vision benchmark suite. IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings, 3354. https://doi.org/10.1109/cvpr.2012.6248074

12. Gege Guo, & Zhenyu Zhang (2022). Road damage detection algorithm for improved YOLOv5. Scientific Reports, 12(1), 15523. https://doi.org/10.1038/s41598-022-19674-8

13. Douglas W. Harwood, & Karin M. Bauer (2015). Effect of Stopping Sight Distance on Crashes at Crest Vertical Curves on Rural Two-Lane Highways. Transportation Research Record Journal of the Transportation Research Board, 2486(1), 45. https://doi.org/10.3141/2486-06

14. Indiana Department of Transportation. Design Manual, Part 5, Volume 1, Chapter 42, Figure 42-1A (stopping sight distance) and Chapter 44, Figure 44-3A (K values for crest vertical curves), metric edition. https://www.in.gov/dot/div/contracts/standards/

15. Kristofer D. Kusano, & Hampton Clay Gabler (2015). Comparison of Expected Crash and Injury Reduction from Production Forward Collision and Lane Departure Warning Systems. Traffic Injury Prevention, 16(sup2), S109. https://doi.org/10.1080/15389588.2015.1063619

16. Xiong Li, Jiawei Tan, Anfeng Liu, Pandi Vijayakumar, Neeraj Kumar, & Mamoun Alazab (2020). A Novel UAV-Enabled Data Collection Scheme for Intelligent Transportation System Through UAV Speed Control. IEEE Transactions on Intelligent Transportation Systems, 22(4), 2100. https://doi.org/10.1109/tits.2020.3040557

17. Pablo Álvarez López, Evamarie Wießner, Michael Behrisch, Laura Bieker-Walz, Jakob Erdmann, Yun-Pang Flötteröd, et al. (2018). Microscopic Traffic Simulation using SUMO. IEEE International Conference on Intelligent Transportation Systems (ITSC), 2575. https://doi.org/10.1109/itsc.2018.8569938

18. Hiroya Maeda, Takehiro Kashiyama, Yoshihide Sekimoto, Toshikazu Seto, & Hiroshi Omata (2020). Generative adversarial network for road damage detection. Computer-Aided Civil and Infrastructure Engineering, 36(1), 47. https://doi.org/10.1111/mice.12561

19. Hiroya Maeda, Yoshihide Sekimoto, Toshikazu Seto, Takehiro Kashiyama, & Hiroshi Omata (2018). Road Damage Detection and Classification Using Deep Neural Networks with Smartphone Images. Computer-Aided Civil and Infrastructure Engineering, 33(12), 1127-1141. https://doi.org/10.1111/mice.12387

20. Hamid Menouar, İsmail Güvenç, Kemal Akkaya, Arif Selcuk Uluagac, Abdullah Kadri, & Adem Tuncer (2017). UAV-Enabled Intelligent Transportation Systems for the Smart City: Applications and Challenges. IEEE Communications Magazine, 55(3), 22. https://doi.org/10.1109/mcom.2017.1600238cm

21. Yifan Pan, Xianfeng Zhang, Guido Cervone, & Liping Yang (2018). Detection of Asphalt Pavement Potholes and Cracks Based on the Unmanned Aerial Vehicle Multispectral Imagery. IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing, 11(10), 3701. https://doi.org/10.1109/jstars.2018.2865528

22. Long Ngo Hoang Truong, Omar E. Mora, Wen Cheng, Hairui Tang, & Mankirat Singh (2021). Deep Learning to Detect Road Distress from Unmanned Aerial System Imagery. Transportation Research Record Journal of the Transportation Research Board, 2675(9), 776. https://doi.org/10.1177/03611981211004973

23. Wenzhe Wang, Bin Wu, Sixiong Yang, & Zhixiang Wang (2018). Road Damage Detection and Classification with Faster R-CNN. IEEE International Conference on Big Data (BigData), 5220. https://doi.org/10.1109/bigdata.2018.8622354

24. Jonathan S. Wood, & Eric T. Donnell (2017). Stopping Sight Distance and Available Sight Distance: New Model and Reliability Analysis Comparison. Transportation Research Record Journal of the Transportation Research Board, 2638(1), 1. https://doi.org/10.3141/2638-01

25. Guangtao Xue, Hongzi Zhu, Zhenxian Hu, Jiadi Yu, Yanmin Zhu, & Yuan Luo (2016). Pothole in the Dark: Perceiving Pothole Profiles with Participatory Urban Vehicles. IEEE Transactions on Mobile Computing, 16(5), 1408. https://doi.org/10.1109/tmc.2016.2597839

26. Fan Yang, Lei Zhang, Sijia Yu, Danil V. Prokhorov, Xue Mei, & Haibin Ling (2019). Feature Pyramid and Hierarchical Boosting Network for Pavement Crack Detection. IEEE Transactions on Intelligent Transportation Systems, 21(4), 1525-1535. https://doi.org/10.1109/tits.2019.2910595

27. Fisher Yu, Haofeng Chen, Xin Wang, Wenqi Xian, Yingying Chen, Fangchen Liu, et al. (2020). BDD100K: A Diverse Driving Dataset for Heterogeneous Multitask Learning. IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings, 2633. https://doi.org/10.1109/cvpr42600.2020.00271
