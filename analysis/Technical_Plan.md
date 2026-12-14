# Technical Plan – Part Inspection System (Jetson Orin)

## 1. One-line idea
Keep a "perfect part" reference image for each variant. When the PLC says "start", take 2 photos, line them up with
the reference, check each known component/weld spot (classical image check + small trained AI per spot),
and send OK/NOK + reason to the embedded controller.

## 2. Runtime flow (every part, target < 3 s of the 30 s budget)
```
[Controller] START + variant code
      │
 1. Capture 2 images (cam 1 = left half, cam 2 = right half), fixed exposure, lights ON
 2. Image quality check (too dark / blurred / camera missing → ERROR output)
 3. Variant check: variant from controller; image cross-check (count/position of brackets) → mismatch = NOK
 4. Alignment: match image to golden reference of that variant (feature matching / template) → corrects small shift
 5. Cut out each inspection region (ROI) from the recipe of that variant:
       components (1–4), MIG welds (2+2), spot welds (per variant)
 6. Decide each ROI:
       a) reference compare – difference score / heat map vs golden image
       b) small AI classifier (OK / missing) trained on client images
       final = both agree → result; disagree → NOK (safe side) + log for review
 7. Combine: all ROIs OK → OK, else NOK + which group failed
 8. Send outputs to embedded controller (RJ45), show result on screen, save images + result
      │
[Controller] OK / NOK / reason bits → machine
```

## 3. I/O handshake (to be matched with client's I/O list)
| Inputs (machine → us) | Outputs (us → machine) |
|---|---|
| Start inspection | System ready |
| Variant bit 0, bit 1 | Busy |
| Reset / acknowledge | Result OK |
| Auto / manual | Result NOK |
| Part present (optional) | Component missing |
| | MIG weld missing |
| | Spot weld missing |
| | System error |

Sequence: Ready=1 → Start=1 → Busy=1, Ready=0 → result bits set → Busy=0 → controller reads →
Start=0 → outputs held until Reset/next Start. Watchdog: no result in X s → Error.
Protocol (Modbus-TCP / TCP socket) as per client's controller document.

## 4. "Recipe" per variant (made once, in teach mode)
For each variant: golden reference images (cam 1, cam 2) + list of ROIs (box, type, name) + thresholds.
ROI positions come from the client-marked CAD/photos. New variant later = new recipe (change request).

## 5. Training / tuning procedure
1. Mount cameras + lights, fix focus/exposure (no auto settings), calibrate mm/pixel.
2. Collect images: ~50 OK parts per variant + NOK parts (each defect type) – from the installed cameras only.
3. Create recipes (golden image + ROIs) for the 4 variants.
4. Cut ROI crops → label OK / missing (NOK crops also made by digitally erasing features from OK images).
5. Train small classifier (e.g. MobileNet/ResNet-18 sized) → export to TensorRT for Jetson.
6. Tune thresholds on a separate validation set: priority = never pass a NOK part; then reduce false rejects.
7. Trial run on line (shadow mode: system decides, operator still checks) → fix false alarms → final release (1 version).

## 6. Software stack
JetPack 6 (Ubuntu 22.04), Python, OpenCV (capture/align/compare), PyTorch for training (on a PC/GPU or cloud),
TensorRT on Jetson, camera SDK (Hikrobot MVS / GenICam), Modbus-TCP/TCP library for I/O, simple operator GUI,
local SQLite/CSV log + image storage with auto-cleanup. Runs as an auto-start service.

## 7. Phases
| Phase | Work | Time |
|---|---|---|
| 1 | I/O list + protocol, layout, camera/lens/light spec freeze | 1 wk |
| 2 | Client: hardware purchase & mounting. GMS: build software skeleton, I/O simulator | 2–3 wk |
| 3 | On-site image collection, recipes | 1–2 wk |
| 4 | Training, tuning, I/O integration | 3 wk |
| 5 | Trial run (shadow mode), validation, handover | 1–2 wk |

## 8. Risks & mitigation
| Risk | Mitigation |
|---|---|
| Components not visible from top | Confirm orientation before hardware purchase |
| Spot welds faint | Early test with real lights in Phase 3; angled light/camera or drop from scope |
| Glare / factory light | Diffuse lights + shroud, fixed exposure |
| False rejects (marker, spatter) | Train with many OK parts, ignore masks, tuned thresholds |
| Few NOK samples | Synthetic defects + deliberately made NOK parts |
