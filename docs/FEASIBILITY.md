# Initial UAVDT Feasibility Check

## Verified Results

The local extracted dataset was inspected at `D:/BU/601/Datasets`.

- 50 sequences with sequence attributes, MOT ground truth, and detection ground truth.
- 40,735 image frames; every annotated frame index resolves to an image in the inspected sequences.
- 18 sequences marked low altitude: 10 train and 8 test.
- MOT annotations parse as nine-column rows with frame indexes, target identities, and positive-width/height boxes.
- Detection ground truth provides occlusion categories and vehicle classes.
- A ground-truth preview was generated for training sequence **M1306**, frames 52, 67, and 82. This is a road intersection with visible vehicles and overlapping/obstructed objects, not model output.
- 86 internal gaps in evaluation-eligible MOT observations were found across low-altitude sequences. These are candidates for manual inspection, not 86 confirmed natural occlusions.

M1306 has 1,200 frames and 74 evaluation-eligible identities. It contains 15 annotation-gap candidates. Other low-altitude training sequences include M0202, M0204, M0604, M0605, M0703, M1005, M1006, M1202, and M1304.

## Reproduce

The source data must retain these directories under the chosen data root:

```text
M_attr/train/ and M_attr/test/
UAV-benchmark-M/<sequence>/img000001.jpg ...
UAV-benchmark-MOTD_v1.0/GT/
```

With Python and pip available, run from the repository root:

```powershell
python -m pip install -r requirements-data-check.txt
python scripts/check_uavdt.py --data-root "D:/BU/601/Datasets" --out results/data_check
```

The check was run successfully with Python 3.12.14 and Pillow 12.3.0. The above pip installation and an independent clean-machine reproduction have not been tested.

Outputs: [machine-readable inventory](../results/data_check/data_check.json) and [ground-truth preview](../results/data_check/annotation_preview.jpg).

## Annotation Interpretation

The toolkit README defines `*_gt.txt` for MOT as frame, ID, box left/top/width/height, evaluation score, in-view, and occlusion placeholder. The script includes rows with evaluation score 1 for identity-gap discovery.

`*_gt_whole.txt` instead contains frame, ID, box left/top/width/height, out-of-view, occlusion, and category. Its occlusion codes are **1: none, 2: large, 3: medium, 4: small**, as documented in the downloaded toolkit. They are categorical codes, not an increasing severity scale.

Green boxes in the preview have occlusion code 1; yellow boxes have other codes. Ignore regions and out-of-view annotations must also be considered during event selection and final evaluation.

## Remaining Checks

Inspect candidate events in their full temporal context, verify identity continuity, and exclude scene exits, ignore-region filtering, annotation omissions, and ambiguous cases. Test YOLO inference/fine-tuning and SORT/OC-SORT integration separately. The current evidence establishes data access and annotation loading, not model performance or complete natural-occlusion suitability.
