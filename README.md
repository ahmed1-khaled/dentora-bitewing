# Dentora Bitewing Caries Segmentation

Bitewing dental X-ray caries segmentation models and their training and evaluation records.

## Project context

This model work was developed as part of the collaborative Dentora project. This repository separates the Bitewing model experiments and supporting records from the full application.

Full project: https://github.com/abdoahmed77/Dentora

## Selected model

V3 is the selected checkpoint based on the saved comparison report.

- File: weights/v3-selected-champion-best.pt
- SHA-256: 69152339b4d04905b61bce0bf7a3007d45a5ca448f414940cec385d4f8307d12
- Reported full-image validation F1: 79.21% at confidence 0.17

## Experimental candidate

V5 is included for traceability, not as the selected model.

- File: weights/v5-experimental-candidate-best.pt
- SHA-256: 424faf39206d816d6b38b3aafa97b0f74b7ba447c280d6c6fd0ffe1986662054
- Reported full-image validation F1: 78.61% at confidence 0.22
- The training record shows one completed epoch, although six epochs were configured.

These are development-validation results from the same comparison report, not clinical accuracy measurements or independent test results.

## Repository contents

- weights/ — selected V3 checkpoint and experimental V5 checkpoint.
- training/ — V5 run arguments, training details, dataset build report, and epoch results.
- reports/ — full-image comparison report and checkpoint integrity record.
- checksums.sha256 — hashes for both model files.

## Validation limitations

- The comparison report evaluates 110 original images.
- The validation split was used during model and threshold selection.
- Source grouping uses filename-derived hashes, not verified patient identity.
- The exported images are not guaranteed to all be Bitewing images.
- The labels have not been confirmed by a dentist.
- Independent patient-level validation and dentist-reviewed annotations are required before any clinical use.

## Safety

This is a research and learning artifact, not a medical device. It must not be used to make clinical decisions. A qualified dental professional must review all findings.

## Model provenance

The Bitewing component is part of the collaborative Dentora project. This repository does not claim ownership of the complete Dentora application or other team members' work.

No general reuse license is granted for the model weights or source data by this repository. Check the terms of the underlying dataset, pretrained components, and upstream project before reuse or redistribution.
