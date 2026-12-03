# Poster and demo asset index

Use the title **UAV-Based Vehicle Tracking and Traffic Analytics**. The research question is how tracker choice changes identity continuity and downstream counts under shared detections.

| Panel | File in this package | Caption |
| --- | --- | --- |
| System | figures/architecture.png | Shared detector and tracker interface connect local video processing with reproducible evaluation. |
| Data | UAVDT M1306 sequence | Use a representative intersection frame from the official dataset. |
| Tracking demo | demo/preview.jpg | Actual ByteTrack Web result with vehicle IDs and the configured counting line. |
| Benchmark | figures/tracker-comparison.png and evidence/tracker-metrics.csv | Three configurations using one YOLO11s cache, two held-out sequences and 1,348 evaluated frames. |
| Failure evidence | figures/gt4.png and figures/gt32.jpg | GT4 illustrates observation loss and position mismatch. GT32 illustrates short association failure despite a high-confidence detection. |
| Traffic validation | figures/counting-line.jpg and evidence/counting-validation.csv | Five GT crossings on M1306, five from ByteTrack and four from OC-SORT. |

The local presentation backup includes the original demo input and rendered MP4. Regenerate the video using the platform setup and task instructions in the main README. The demo directory contains a preview and exported data. The English sequence and narration cues are in VIDEO_OUTLINE.md. Web screenshots or screen recordings can be added after opening the local workspace in Chrome.
