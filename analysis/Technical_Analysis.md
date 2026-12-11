# Part Inspection System – Technical Analysis (for discussion with owner)

Based on: WhatsApp brief (Presence/absence of 4 components + Spot/MIG weld presence & position, 2–3 mm tolerance,
base part 1060 × 200 mm, 4 variants, Jetson) and the 24 files in `Part_Images.rar`.

---

## 1. What the images actually show

| File(s) | Content | Observation |
|---|---|---|
| image001/002/003.png | CAD of **3 variants** | V1: 4 brackets (2 end plates + 2 centre nut‑brackets). V2: 1 orange centre bracket. V3: 1 cyan centre bracket. **4th variant not provided.** |
| Part on Fixture 01–05 | Robot cell, part clamped | Part is surrounded by clamps; robot arm works directly above; busy background, mixed lighting. In top views (03, 04) the **top face shows only holes/studs and the MIG joints** – the centre brackets are **not visible** from the top in these shots. |
| Part Base Total 01–02 | Whole part on floor | This side shows the **4 components**: 2 end reinforcement plates (with weld nut + studs) and 2 hat‑shaped nut brackets. |
| Part from Bottom 01–07 | Close‑ups of that side | Weld nuts, weld studs, oval projection/spot weld marks clearly visible in close‑up. |
| Comp to Check 01–06 | Close‑ups, 2 bars per photo | Hat bracket with weld nut + ~6 round weld marks on its flanges; MIG beads at both end‑bracket joints (2 short beads per joint). Bracket position differs between the two bars → variant difference. Hand‑written marker text ("R", numbers) on parts. |
| MIG Weld to Inspect 01 | MIG joint close‑up | Two short beads (~25–30 mm) with heat tint and spatter – clearly visible. |

**Image quality:** all mobile photos, 1200 × 1600 px (WhatsApp compressed), different angles/distances/lighting,
often 2 parts in one frame, **zero defect (NG) examples**.
In the full‑part photo the resolution is ~0.75 mm/pixel – too coarse for a 2 mm check.

### Key observations
1. **Components seem to be on the face that points DOWN on the fixture.** If true, a camera above the fixture cannot see them while clamped → inspect after unloading (flip / separate stand) or camera from below (fixture blocks it).
2. **MIG welds are at the beam–end‑bracket joints and visible from the top** – good.
3. **Spot welds:** small round marks on bracket flanges; visible in close‑ups but low contrast on shiny galvanised steel. Exact spot‑weld count/locations must be confirmed on a drawing.
4. **Very reflective surface** – strong glare in all photos.
5. **Normal variation on good parts** (marker writing, scratches, heat tint, spatter) – the system must ignore these or it will reject good parts.
6. **Variants differ strongly** (1 vs 4 brackets, different bracket shapes/positions) – automatic variant identification is easy.

---

## 2. Proof‑of‑concept test done on the given image

`tools/reference_compare_demo.py` – took a good image, digitally removed the weld nut, one stud and one projection weld,
then shifted/rotated it (1.2°, 14 px) and changed brightness to simulate re‑loading.
The program aligned it to the reference, built a difference heat map and flagged all 3 defects.

![demo](images/demo_panel.jpg)

* Time on a 4‑core 2.3 GHz Intel server CPU: **~70 ms per 2 MP image** (align 60 ms + compare 11 ms).
* Honest caveat: digital defects are easier than real ones, and this used the same photo as reference. Real performance must be proven on images from the final camera.

Plain black/white thresholding alone is **not** enough – glare makes the shiny metal blob together:

![bw](images/otsu_bw.jpg)

---

## 3. Which technique? (training vs no training)

| Approach | Needs | Output | Good for | Weak for |
|---|---|---|---|---|
| **A. Reference compare + ROI rules** (classical OpenCV) | 2–5 good images per variant from the final camera; no labelling | Heat map + boxes + measured position (mm) | Presence/absence, position ±2 mm, variant ID, MIG presence | Lighting changes, harmless marks (needs masks/tuning) |
| **B. Object detection (YOLO‑nano)** – trained | 150–300 labelled images per variant, incl. NG | Box + class per component | "Wrong component", robust to lighting | Labelling effort; precise mm position less accurate than A |
| **C. Anomaly detection (PatchCore/PaDiM, Anomalib)** – trained on good parts only | 50–200 good images | Heat map of "unusual" areas | Catches unexpected defects | Flags harmless marks; heavier compute; threshold tuning |
| **D. Small OK/NG classifier per ROI** | ~50+ OK and NG crops per ROI (NG can be synthetic) | OK/NG per weld/component | Spot weld presence where contrast is low | Needs NG samples |

**Recommendation (low budget): Approach A as the main engine**, add D only for checks where A is not reliable
(likely spot welds). Keep B/C as an upgrade, not in the base scope.
The "black‑and‑white / heat map" idea = approach A (and C) output; it's used *after* alignment and lighting normalisation, not as plain thresholding.

**Can we train a model on the given dataset?** Not reliably. The given photos are good for understanding the part and
defining check points, but a model must be trained/tuned on images from the **fixed production camera and lighting**.
A data‑collection phase (≈50–100 good parts per variant + 10–20 deliberately bad parts per defect type) is required.

---

## 4. Hardware

### Compute
Our test: ~70 ms per 2 MP image on a server CPU. With 2–3 cameras of 5 MP, the classical approach needs roughly:

| Device | Classical (A) | YOLO‑nano (B) | Anomaly (C) | Verdict |
|---|---|---|---|---|
| Raspberry Pi 5 (8 GB) | ~0.3–0.6 s/image – OK | ~0.3–0.5 s – OK‑ish | Slow (seconds) | Fine for demo; not industrial (SD card, heat, limited USB3, camera SDK support) |
| Jetson Nano (old, 4 GB) | OK | OK with TensorRT | Marginal | **Discontinued, old software (Ubuntu 18.04)** – avoid for a new project |
| **Jetson Orin Nano 8 GB** | Very fast | ~10–30 ms | OK | **Recommended if client wants Jetson** |
| Intel i5 8th gen PC | Very fast | ~50–100 ms (OpenVINO) | ~0.5–2 s | **Fully sufficient**, no GPU needed; cheapest robust option (industrial fanless PC preferred) |
| Big GPU PC | Overkill | – | – | Only useful for *training*, not for running |

Compute is **not** the bottleneck – camera, lighting and mounting are. Training (if any) can be done on any GPU laptop / Google Colab.


### Confirmed: hardware = NVIDIA Jetson Orin
* Any Orin model (Orin Nano 8 GB / Orin NX / AGX Orin) is more than enough. Orin Nano 8 GB is sufficient; NX/AGX only add headroom.
* Software: JetPack 6 (Ubuntu 22.04), OpenCV for the reference‑compare checks, TensorRT if a small AI model (YOLO / classifier) is added later.
* Camera connection on Orin:
  * **USB3** – several USB3 ports; good if cameras are within ~3 m of the Jetson.
  * **GigE/PoE** – the dev kit has only **one** Ethernet port, so multiple GigE cameras need a small PoE switch (or an extra network card). Cameras are triggered one after another, so one 1 Gb link is enough.
  * **MIPI‑CSI** ribbon cameras – cheap, but the cable is very short (<1 m) and sensitive to noise; not suitable for a welding cell unless GMSL extenders are used (adds cost).
* Store images on an **NVMe SSD**, not on an SD card.
* Use an **industrial enclosure** with dust protection and cooling (welding fumes, spatter).
* Digital I/O for PLC/tower light: through Jetson GPIO + an isolated relay/opto board, or a USB/Ethernet I/O module or Modbus‑TCP to the PLC.

### Cameras
Resolution need: 2 mm tolerance → ≤0.25–0.3 mm/pixel; spot weld (~5–6 mm) → ≥15 px across.

| Setup | mm/pixel | OK? |
|---|---|---|
| 1 × 5 MP covering ~1200 mm | ~0.5 | No |
| 1 × 20 MP covering ~1200 mm | ~0.22 | Possible, but big glare area, long distance |
| **2 × 5 MP, ~650 mm each** | ~0.27 | **Yes – recommended baseline** |
| 3 × 5 MP | ~0.18 | Yes, if spot welds need more detail |
| + 2 angled cameras at MIG joints | – | Only if top view of MIG beads is not enough |

**USB webcams:** OK for a demo only. Problems: autofocus/auto‑exposure drift (changes scale/brightness), rolling shutter,
poor lenses, USB cable limit (~3–5 m), electrical noise from welding equipment.
**Production:** industrial camera with fixed lens and locked exposure – USB3 if the PC is within ~3 m,
**GigE/PoE** if cable is longer (typical in a welding cell). Brands: Hikrobot, Basler, Daheng (all have ARM/Jetson SDKs).

### Lighting & mounting
Diffuse bar/dome lights + a shroud to cut factory light and glare; rigid mount away from the robot path and spatter
(protective window). This matters more than the computer.

### Indicative budget (approx., verify with vendors)
| Item | Approx. cost (INR) |
|---|---|
| Jetson Orin Nano 8 GB (or i5 industrial PC) | 30–45k (i5 used PC 15–25k / industrial 40–70k) |
| 2 × industrial 5 MP camera + lens | 50–90k |
| Lighting (2–3 bar lights) + controller | 15–40k |
| Mounting frame, enclosure, cables | 15–30k |
| Monitor, tower light / PLC I/O | 10–20k |

---

## 5. Proposed approach (one version)

1. **Station**: inspect after welding, when clamps open – ideally on a simple inspection stand (or in‑fixture only if the components face the camera).
2. **Capture**: 2 fixed industrial cameras + diffuse lights, triggered by PLC signal or operator button.
3. **Variant ID**: from PLC/operator, or automatically by template match.
4. **Align** image to the golden reference of that variant (corrects small shifts).
5. **Check each predefined region**: component present? correct position (±2–3 mm)? correct orientation? weld present?
6. **Output**: OK/NG on screen with marked defect, image + result saved; optional OK/NG signal to PLC / tower light.
7. **Validation** on collected images; report detection rate & false‑reject rate.

### Assumptions / exclusions to state
* Only the 4 given variants; new variants = change request.
* Fixed fixture/stand, fixed cameras, controlled lighting.
* Presence and position only – **no weld strength, penetration, porosity or crack inspection**.
* "Wrong component" detectable only if it looks visibly different.
* Orientation detectable only if the component is visibly asymmetric.
* Anything outside the trained/reference patterns may not be detected.
* Client provides access for data collection and deliberately bad sample parts.
* One delivered version; no continuous retraining.

---

## 6. Questions for the owner

**Process & location**
1. Inspect inside the robot cell while clamped, or after unloading / on a separate stand?
2. On the fixture, which face points up? Are the 4 components on the top or the bottom face?
3. Where does the camera have space without hitting the robot or clamps? Is a photo or layout of the cell available?
4. Cycle time per part? How many parts per shift?

**Part & variants**
5. Can you share the 4th variant (CAD/photos)? Which components does each variant have?
6. What exactly are the "4 components" – the 2 end plates + 2 nut brackets?
7. How many spot welds and MIG welds per variant, and where? Can you mark them on a drawing?
8. What does "wrong component" mean in practice (e.g., wrong nut size, LH/RH bracket)? How different do they look?
9. Can a component physically be welded in the wrong orientation, or does the fixture prevent it?

**Data**
10. Can we capture images on site with our camera (~50–100 parts per variant)?
11. Can you provide deliberately bad parts (missing nut, missing weld, shifted bracket)?

**Integration**
12. Should the system send OK/NG to a PLC? Which PLC and signal type? Is a reject or stop mechanism needed?
13. Must results/images be stored, with traceability (part number, QR code)?

**Commercial**
14. Who supplies the hardware – us or the client? What is the budget range?
15. Is a Jetson mandatory, or is an industrial PC acceptable?
16. Expected accuracy and acceptance criteria? What false‑reject rate is acceptable?
17. Timeline? Is there an on‑site support or trial period?
