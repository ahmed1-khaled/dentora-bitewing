# Dentora Bitewing

[![Model integrity](https://github.com/ahmed1-khaled/dentora-bitewing-caries-segmentation/actions/workflows/model-integrity.yml/badge.svg)](https://github.com/ahmed1-khaled/dentora-bitewing-caries-segmentation/actions/workflows/model-integrity.yml)

Bitewing dental X-ray caries segmentation model artifacts, training records, and evaluation notes.

## Project context

This repository contains the Bitewing model component from the collaborative Dentora project. The complete application is available in the [Dentora repository](https://github.com/ahmed1-khaled/Dentora).

![Bitewing workflow and validation](assets/bitewing-validation.svg)

**The Dentora project was developed collaboratively by the team, with visible code contributions from [Ahmed Khaled](https://github.com/ahmed1-khaled) and [Ahmed-Mohsen-101](https://github.com/Ahmed-Mohsen-101).**

## Selected model

V3 is the selected checkpoint based on the saved comparison report.

- File: `weights/v3-selected-champion-best.pt`
- SHA-256: `69152339b4d04905b61bce0bf7a3007d45a5ca448f414940cec385d4f8307d12`
- Reported full-image validation F1: **79.21%** at confidence **0.17**

## Experimental candidate

V5 is retained for experiment traceability and is not the selected checkpoint.

- File: `weights/v5-experimental-candidate-best.pt`
- SHA-256: `424faf39206d816d6b38b3aafa97b0f74b7ba447c280d6c6fd0ffe1986662054`
- Reported full-image validation F1: **78.61%** at confidence **0.22**
- The saved training record shows one completed epoch, although six epochs were configured.

Both reported F1 values come from the same development-validation comparison. They are not independent test results or clinical accuracy measurements.

## Repository structure

- `weights/` — selected V3 checkpoint and experimental V5 checkpoint.
- `training/` — V5 arguments, training details, dataset build report, and epoch results.
- `reports/` — full-image comparison report and checkpoint integrity record.
- `checksums.sha256` — integrity hashes for both model files.

## Verify checkpoint files

PowerShell:

```powershell
Get-FileHash .\weights\v3-selected-champion-best.pt -Algorithm SHA256
Get-FileHash .\weights\v5-experimental-candidate-best.pt -Algorithm SHA256
```

Linux/macOS:

```bash
sha256sum weights/v3-selected-champion-best.pt weights/v5-experimental-candidate-best.pt
```

Compare the output with `checksums.sha256`.

## Evaluation scope and limitations

- The saved comparison report covers 110 original images.
- The validation split was used during model and confidence-threshold selection.
- Source grouping uses filename-derived hashes, not verified patient identity.
- The exported images are not guaranteed to all be Bitewing images.
- The labels have not been confirmed by a dentist.
- Independent patient-level evaluation and dentist-reviewed annotations are required before any clinical assessment.

## Safety

This is a research and learning artifact, not a medical device. It must not be used to make clinical decisions. All findings require review by a qualified dental professional.

## Contribution and ownership

The Bitewing component is documented here as part of a collaborative project. This repository does not claim sole authorship of the complete Dentora application or of work contributed by other team members.

No general reuse license is granted for the model weights or source data by this repository. Check the applicable dataset terms and contributor permissions before reuse or redistribution.
