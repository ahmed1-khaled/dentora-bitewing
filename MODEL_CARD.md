# Model Card

## Intended use
Research and educational exploration of caries segmentation on dental radiographs, with a focus on Bitewing images.

## Out-of-scope use
Diagnosis, treatment planning, screening decisions, or autonomous clinical use.

## Model selection
V3 is retained as the selected checkpoint because the saved comparison report records a higher full-image validation F1 than V5. V5 remains an experimental candidate.

## Known limitations
The validation labels have not been dentist-adjudicated, source modality is not guaranteed for every image, and filename-derived grouping is not proof of patient-level separation. The validation split was also used for selection and threshold tuning.

## Required next evaluation
Use an independent patient-level dataset with dentist-reviewed annotations, report suitable segmentation measures, and obtain clinical review before any real-world use.
