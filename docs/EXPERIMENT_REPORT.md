# EC601 final research report

## Research question

How do tracking choices affect vehicle identity continuity in UAV video and the counts derived from those trajectories? The project implements a local video workflow for demonstration and a cached experiment workflow for comparing trackers.

## System and protocol

The application uses Flask and Waitress, a local MariaDB task store, pretrained YOLO11s, and OpenCV/FFmpeg. It exports a labeled H.264 result, standardized trajectory observations, directional line-crossing events, and flow in vehicles per minute. Tracker instances are isolated by task.

The benchmark fixes YOLO11s at image size 960, confidence 0.10 and NMS IoU 0.70 using COCO car, bus and truck. ByteTrack, OC-SORT, and TrackTrack receive identical post-NMS box arrays. TrackTrack uses sparse optical flow for camera motion compensation and has ReID disabled. TrackEval 1.3.0 combines results on 1,348 frames from official UAVDT test sequences M0801 and M1401. The results describe this subset.

## Tracker comparison

| Tracker | HOTA | IDF1 | MOTA | ID switches | Cached update FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| ByteTrack | 45.42% | 63.37% | 27.37% | 33 | 404.54 |
| OC-SORT | 45.19% | 63.40% | 33.01% | 63 | 280.21 |
| TrackTrack | 44.47% | 64.61% | 40.49% | 3 | 103.68 |

TrackTrack had fewer identity switches and higher MOTA, while ByteTrack had the highest HOTA and cached update rate. Cached FPS excludes decoding, detection, rendering and export. Separately, on M0801, actual JPEG-decode-through-track throughput over two trials was 18.25–18.73 FPS for ByteTrack and 18.88–19.17 FPS for OC-SORT. TrackTrack was measured only in the cached update comparison.

## Failure analysis and controlled variant

GT4 in M1306 shows an extended interruption of usable observations followed by a prediction mismatch. GT32 shows a short association failure despite a high-confidence detection and an old trajectory still in the lost state. These cases motivated testing a conservative recovery pass for recently lost trajectories with a unique nearby candidate of similar size.

With the same held-out cache, adding short-gap recovery to OC-SORT reduced ID switches from 63 to 53. HOTA moved from 45.19% to 45.16% and MOTA from 33.01% to 32.86%. Neither selected failure case recovered its original ID, and development-sequence cross-identity mixing candidates increased from three to five. The variant remains opt-in for research.

## Traffic validation

UAVDT M1306 frames 1–90 were evaluated against marked GT. The fixed image-space line runs from (0.49, 0.31) to (0.49, 0.50). Five GT trajectories crossed within the configured segment. ByteTrack counted five, and OC-SORT counted four. The errors were 0 and 1 respectively, or 0% and 20%. This short case illustrates a downstream difference under identical detection inputs. Camera motion, short gaps, missed detections and track fragmentation can shift crossing counts. Counting uses a single event per ID in each direction.

## Conclusion

The local system connects vehicle tracking to inspectable traffic data. The controlled results show that tracker choice can change identity metrics and counting outcomes in different ways. The main remaining research questions are whether these trade-offs persist on more routes, and whether registration and improved detector coverage reduce counting errors.

The evidence directory provides metrics, manifests and case observations. Figures include the system architecture, benchmark comparison, source imagery and tracked failure examples.
