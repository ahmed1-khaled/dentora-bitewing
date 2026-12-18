# Dentora Bitewing Model Card

## Model authorship and ownership

The Bitewing model development, saved training records, validation analysis, and checkpoint selection are credited solely to [Ahmed Khaled](https://github.com/ahmed1-khaled). Project-level contributors to the wider Dentora application are credited separately in the [main Dentora repository](https://github.com/ahmed1-khaled/Dentora).

## Model identity

| Field | Value |
|---|---|
| Project | Dentora |
| Modality | Bitewing-style dental radiographs |
| Task | One-class caries instance segmentation |
| Class mapping | `0: caries` |
| Selected checkpoint | `weights/v3-selected-champion-best.pt` |
| Experimental checkpoint | `weights/v5-experimental-candidate-best.pt` |
| Framework | Ultralytics YOLO segmentation |
| Application inference | 2 × 2 overlapping tiles, full-image coordinate merge, global NMS |

## Intended use

Research and educational exploration of candidate caries-region segmentation on dental radiographs, with a focus on supporting qualified dental professionals during image review.

The model can return candidate regions and confidence scores for further inspection. It does not determine whether a patient has caries and does not provide treatment recommendations.

## Out-of-scope use

- Autonomous diagnosis or treatment planning.
- Clinical screening decisions without professional review.
- Replacing dentist interpretation.
- Claims of clinical accuracy, regulatory clearance, or validated patient-level generalization.

## Selected checkpoint and validation evidence

V3 is the selected checkpoint because it achieved the higher full-image validation F1 in the saved V3/V5 comparison.

| Metric | V3 selected | V5 experimental |
|---|---:|---:|
| Confidence threshold | 0.17 | 0.22 |
| TP | 402 | 384 |
| FP | 121 | 101 |
| FN | 90 | 108 |
| Precision | 0.7686 | 0.7918 |
| Recall | 0.8171 | 0.7805 |
| F1 | 0.7921 | 0.7861 |

The evaluation covers the same 110-image development-validation set and 492 ground-truth caries boxes. It uses greedy centroid-in-box matching on original-image coordinates after tiled inference. Confidence thresholds were selected on this same split.

These values are not mask-IoU metrics, an independent external test, or clinical accuracy estimates.

## Application inference protocol

The selected configuration uses:

- 2 × 2 overlapping tile grid.
- Tile width and height each equal to 60% of the original image dimensions.
- 640-pixel model input.
- Per-tile confidence floor 0.001.
- Per-tile maximum detections 200.
- Global cross-tile box NMS at IoU 0.02.
- Final V3 confidence threshold 0.17.
- Test-time augmentation disabled.

A direct whole-image prediction is not equivalent to this protocol and must not be used to claim reproduction of the reported validation F1.

## Training record status

The V5 checkpoint was trained using YOLOv8n-Seg initialised from the V3 caries checkpoint. Six epochs were configured, but the saved training record contains one completed epoch. V5 remains an experiment record and is not the selected application checkpoint.

The V3/V5 comparison report records filename-derived grouping. This is a heuristic and does not establish patient-level independence.

## Known limitations

- The validation set is small: 110 images and 492 caries annotations.
- Confidence-threshold selection used this same development-validation set.
- The exported images are not guaranteed to all be Bitewing-only.
- The labels have not been dentist-adjudicated.
- Filename-derived groups are not verified patient identifiers.
- There is no independent clinical validation.
- No calibrated probability claim is supported by the saved evidence.

## Required next evaluation

Use an independent patient-level dataset, dentist-reviewed reference annotations, a prespecified inference protocol and threshold, and an external evaluation plan. Report both instance-level segmentation metrics and full-image detection metrics with clearly defined matching rules.

## Artifacts and traceability

The repository contains the two checkpoints, SHA-256 hashes, training records, and the V3/V5 full-image comparison report. The original image dataset and labels are not mirrored in this repository.

See [README.md](README.md) for setup, usage, evaluation, and integrity-verification instructions.
