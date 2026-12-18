# Dentora Bitewing — Caries Segmentation

[![Model integrity](https://github.com/ahmed1-khaled/dentora-bitewing/actions/workflows/model-integrity.yml/badge.svg)](https://github.com/ahmed1-khaled/dentora-bitewing/actions/workflows/model-integrity.yml)

**A one-class dental-radiograph segmentation model for candidate caries regions in Bitewing-style images.**

This repository contains the selected V3 checkpoint, an experimental V5 checkpoint, their integrity hashes, training records, and full-image validation comparisons. It documents the Bitewing model component used by the collaborative [Dentora application](https://github.com/ahmed1-khaled/Dentora); it is not a complete dental application or a self-contained dataset package.

**Dentora project team:** [Ahmed Khaled](https://github.com/ahmed1-khaled), **Abdelrahman**, and [Ahmed Mohsen](https://github.com/Ahmed-Mohsen-101).

![Bitewing tiling workflow and validation comparison](assets/bitewing-validation.svg)

> [!WARNING]
> Research and educational use only. This checkpoint is not a medical device and must not be used for diagnosis, treatment planning, autonomous screening, or clinical decisions. All candidate findings require review by a qualified dental professional.

## Table of contents

- [At a glance](#at-a-glance)
- [Checkpoint comparison](#checkpoint-comparison)
- [Selected V3 checkpoint](#selected-v3-checkpoint)
- [Experimental V5 checkpoint](#experimental-v5-checkpoint)
- [Inference protocol](#inference-protocol)
- [Using the model](#using-the-model)
- [Reproducing the validation evaluation](#reproducing-the-validation-evaluation)
- [Validation analysis notebook](#validation-analysis-notebook)
- [Repository contents](#repository-contents)
- [Integrity verification](#integrity-verification)
- [Dataset and evaluation limitations](#dataset-and-evaluation-limitations)
- [Integration with Dentora](#integration-with-dentora)
- [Safety, reuse, and credits](#safety-reuse-and-credits)

## At a glance

| Property | Value |
|---|---|
| Task | Instance segmentation of candidate caries regions |
| Classes | One class: `caries` (class ID 0) |
| Selected checkpoint | V3 — `v3-selected-champion-best.pt` |
| Experimental checkpoint | V5 — `v5-experimental-candidate-best.pt` |
| Framework | Ultralytics YOLO segmentation |
| Input protocol | Four overlapping tiles per full image |
| Model input size | 640 pixels per tile |
| Selected V3 threshold | 0.17 |
| Full-image validation set | 110 images, 492 caries annotations |

The two checkpoint files are retained for traceability. V3 is the selected model for the documented Dentora integration. V5 is kept as an experimental candidate rather than being presented as a better model.

## Checkpoint comparison

The comparison report evaluates both checkpoints on the same 110-image development-validation set using a full-image tiled protocol and greedy centroid-in-box matching.

| Checkpoint | Best confidence | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **V3 — selected** | **0.17** | 402 | 121 | 90 | 0.7686 | **0.8171** | **0.7921** |
| V5 — experimental | 0.22 | 384 | 101 | 108 | **0.7918** | 0.7805 | 0.7861 |

V5 has slightly higher precision at its selected threshold, but lower recall and a lower overall F1 than V3. V3 therefore remains the selected checkpoint in the saved comparison.

**How to interpret this table**

- TP: matched ground-truth caries boxes.
- FP: predictions not matched to a ground-truth box.
- FN: ground-truth boxes not matched by a prediction.
- Precision measures how many retained predictions were matched.
- Recall measures how many labelled regions were recovered.
- F1 is the harmonic mean of precision and recall.

These are **box-level full-image detection metrics produced from a segmentation model**. The evaluator matches lesions with a greedy centroid-in-box rule; the values are not mask-IoU segmentation metrics. The confidence threshold was selected on the same validation set, so this is not an independent test result.

![Bitewing V3 and V5 validation threshold comparison](assets/bitewing-threshold-comparison.svg)

The chart is derived from the committed `reports/full-image-validation-v3-vs-v5.json`. The left panel plots F1 across the saved confidence thresholds; the right panel compares precision, recall, and F1 at the selected operating point for each checkpoint.

## Selected V3 checkpoint

- **Path:** `weights/v3-selected-champion-best.pt`
- **Size:** 6,764,788 bytes (approximately 6.45 MiB)
- **SHA-256:** `69152339b4d04905b61bce0bf7a3007d45a5ca448f414940cec385d4f8307d12`
- **Selected threshold:** 0.17
- **Validation counts:** 402 TP / 121 FP / 90 FN
- **Validation F1:** 0.7921

V3 is the checkpoint copied into the main Dentora application's `ai_models/bitewing/` folder. Its class mapping is caries only. It is not an enamel-plus-caries detector.

## Experimental V5 checkpoint

- **Path:** `weights/v5-experimental-candidate-best.pt`
- **Size:** 26,558,628 bytes (approximately 25.33 MiB)
- **SHA-256:** `424faf39206d816d6b38b3aafa97b0f74b7ba447c280d6c6fd0ffe1986662054`
- **Architecture recorded in the training details:** YOLOv8n-Seg
- **Configured training:** 6 epochs, batch size 6, image size 640, AdamW optimizer, initial learning rate 0.00005
- **Completed training:** 1 epoch is recorded in `training/v5-results.csv`

The V5 checkpoint is included to preserve experiment history. Its one completed epoch must not be described as a completed six-epoch training run.

### V5 dataset-build record

The saved dataset-build report records:

| Split | Source images | Tiles | Caries polygons |
|---|---:|---:|---:|
| Train | 878 | 3,512 | 6,271 |
| Validation | 110 | 440 | 780 |

The training selection policy retained up to two distinct training variants per filename-derived source-group hash. The report records zero hash groups crossing the train/validation split, but explicitly notes that the hash is filename-derived and is **not verified patient identity**.

## Inference protocol

The reported V3 result depends on the complete-image inference protocol. A direct full-image prediction is not equivalent.

### Processing stages

1. Read the original radiograph and convert it to RGB.
2. Compute a tile width and height equal to 60% of the original image dimensions.
3. Place a 2 × 2 grid of overlapping tiles across the original image.
4. Run YOLO segmentation on each tile with a 640-pixel model input.
5. Keep class ID 0 predictions and map their boxes and polygon coordinates back to the original image.
6. Merge cross-tile duplicates using global box NMS at IoU 0.02.
7. Apply the selected confidence threshold of 0.17.
8. Draw the retained candidate regions and return them for clinician review.

### Important configuration values

| Setting | Value |
|---|---:|
| Tile grid | 2 × 2 |
| Tile fraction | 0.60 |
| Model input size | 640 |
| Per-tile confidence floor | 0.001 |
| Per-tile maximum detections | 200 |
| Global cross-tile NMS IoU | 0.02 |
| V3 final confidence threshold | 0.17 |
| Test-time augmentation | Disabled |

The global NMS threshold is applied after tile predictions have been mapped back into original-image coordinates. It is not the same as the detector's internal per-tile NMS setting.

## Using the model

### Verify that a checkpoint loads

Install an Ultralytics version compatible with the checkpoint and your installed PyTorch build. The model-only repository does not provide a single universal Python environment for every operating system and CUDA version.

A basic load check:

```python
from ultralytics import YOLO

model = YOLO("weights/v3-selected-champion-best.pt")
print(model.names)
```

Expected class mapping: class 0 is caries.

### Do not use a direct prediction as the reported benchmark

The following is only a quick checkpoint-load / single-image smoke test:

```python
from ultralytics import YOLO

model = YOLO("weights/v3-selected-champion-best.pt")
results = model.predict(
    source="path/to/radiograph.jpg",
    imgsz=640,
    conf=0.17,
)
```

This does **not** implement the documented 2 × 2 overlapping-tile workflow, coordinate remapping, or cross-tile global NMS. Do not compare the output of this snippet with the 0.7921 validation F1.

For the production-like Dentora inference path, use the [Bitewing implementation in the main application](https://github.com/ahmed1-khaled/Dentora/blob/main/backend/app/services/ai_models.py) and its [inference configuration](https://github.com/ahmed1-khaled/Dentora/blob/main/ai_models/bitewing/inference_config.json).

## Reproducing the validation evaluation

The evaluation script is maintained in the main Dentora repository:

[`evaluate_full_image_validation.py`](https://github.com/ahmed1-khaled/Dentora/blob/main/ai_models/bitewing/tools/evaluate_full_image_validation.py)

The original validation images and label files are not included in this model repository. To reproduce the evaluation, provide the same validation set with 110 JPG files and the corresponding YOLO segmentation labels containing 492 caries annotations.

Example command after obtaining the data:

```bash
python evaluate_full_image_validation.py \
  --model weights/v3-selected-champion-best.pt \
  --images /path/to/validation/images \
  --labels /path/to/validation/labels \
  --out reports/reproduced-v3-validation.json \
  --imgsz 640 \
  --tile-fraction 0.60 \
  --grid 2 \
  --nms-iou 0.02 \
  --device cpu \
  --conf-floor 0.001
```

Use `--device 0` when a compatible CUDA GPU is available. The evaluator checks for the expected image and ground-truth counts and writes a JSON report containing the confidence-threshold comparison.

The original dataset and its labels must be used under their own terms. They are not mirrored here.

## Validation analysis notebook

[**Open the Bitewing V3/V5 validation analysis notebook**](notebooks/bitewing-validation-analysis.ipynb).

This notebook reads the committed JSON comparison report and recreates the threshold and metric comparison charts. It is a **report-analysis notebook**, not the original checkpoint-training notebook. The model-training records and the one-epoch V5 status remain documented under [Experimental V5 checkpoint](#experimental-v5-checkpoint).

The original validation radiographs and segmentation labels are not included in this repository, so the notebook does not rerun inference. To reproduce the model evaluation itself, use the full-image evaluator linked in the next section and provide the original validation data.

## Repository contents

~~~text
dentora-bitewing/
├── .github/
│   └── workflows/
│       └── model-integrity.yml
├── assets/
│   ├── bitewing-validation.svg
│   └── bitewing-threshold-comparison.svg
├── notebooks/
│   └── bitewing-validation-analysis.ipynb
├── weights/
│   ├── v3-selected-champion-best.pt
│   └── v5-experimental-candidate-best.pt
├── training/
│   ├── v5-args.yaml
│   ├── v5-dataset-build-report.json
│   ├── v5-results.csv
│   └── v5-training-details.txt
├── reports/
│   ├── full-image-validation-v3-vs-v5.json
│   └── v5-checkpoint-integrity.json
├── MODEL_CARD.md
├── checksums.sha256
└── README.md
~~~

The repository contains model artifacts and supporting records. It does not include the complete source training dataset, dataset labels, or a full end-to-end training pipeline.

## Integrity verification

The `checksums.sha256` file contains the expected SHA-256 digest for each checkpoint.

**Linux / macOS**
```bash
sha256sum --check checksums.sha256
```

**Windows PowerShell**
```powershell
Get-FileHash .\weights\v3-selected-champion-best.pt -Algorithm SHA256
Get-FileHash .\weights\v5-experimental-candidate-best.pt -Algorithm SHA256
```

Compare the printed hashes with `checksums.sha256`.

The GitHub Actions integrity workflow verifies both checkpoint hashes and parses the JSON reports and training records on relevant changes.

## Dataset and evaluation limitations

The current validation evidence has important limitations:

- It covers 110 development-validation images and 492 labelled caries boxes.
- The same validation split was used for confidence-threshold selection.
- Filename-derived grouping is a heuristic, not verified patient-level separation.
- The exported images are not guaranteed to all be Bitewing radiographs.
- The labels have not been dentist-adjudicated.
- There is no independent external test set or clinical validation in this repository.
- A confidence score is not a calibrated probability of disease.

An appropriate next evaluation requires an independent patient-level dataset, dentist-reviewed annotations, predefined thresholds, and a clinically reviewed evaluation protocol.

## Integration with Dentora

The main [Dentora application](https://github.com/ahmed1-khaled/Dentora) includes the backend model registry and the selected production-integrated Bitewing checkpoint.

Relevant implementation files:

- [Model dispatch and inference](https://github.com/ahmed1-khaled/Dentora/blob/main/backend/app/services/ai_models.py)
- [Bitewing inference settings](https://github.com/ahmed1-khaled/Dentora/blob/main/ai_models/bitewing/inference_config.json)
- [Full-image validation evaluator](https://github.com/ahmed1-khaled/Dentora/blob/main/ai_models/bitewing/tools/evaluate_full_image_validation.py)

The integration uses a one-class caries model and formats each retained candidate region as a finding for the review UI. The application does not replace clinician interpretation.

## Safety, reuse, and credits

This model is for research and education only. It must not be used to diagnose a patient or determine treatment. A qualified dental professional must independently review the original radiograph and all candidate findings.

No `LICENSE` file is included in this repository. The dataset terms and contributor permissions may impose additional restrictions. Do not assume the weights or source data are freely reusable or commercially redistributable.

This is a model component of the collaborative Dentora project. Public code history for the wider project includes [Ahmed Khaled](https://github.com/ahmed1-khaled) and [Ahmed-Mohsen-101](https://github.com/Ahmed-Mohsen-101).
