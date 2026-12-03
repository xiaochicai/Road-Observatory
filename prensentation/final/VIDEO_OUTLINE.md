# Presentation video outline

Target running time 4:10. Use the real input and tracked result from the demo directory, and use the figures and evidence supplied with this package.

| Time | Picture | English narration cues |
| --- | --- | --- |
| 0:00–0:30 | UAVDT intersection image | “A drone can observe several lanes at once, but useful traffic data depends on following the same car across frames. Occlusion, small boxes, and camera motion make that difficult.” |
| 0:30–1:15 | Local Web upload, completed result or supplied MP4 | “I select ByteTrack and set a short counting line. The application draws boxes, track IDs, and the line. The exports include raw trajectories, line-crossing events, and counts per time window.” If the waiting period is edited, add the caption “Processing wait shortened.” |
| 1:15–1:55 | Architecture figure | “The same pretrained YOLO11s generates detections. In the research workflow I cache these boxes so ByteTrack, OC-SORT, and TrackTrack see identical detector output. TrackEval scores the tracks against identity annotations.” |
| 1:55–2:40 | Tracker comparison and table | “Across two held-out UAVDT sequences, TrackTrack had 3 identity switches compared with 33 for ByteTrack and 63 for OC-SORT. It also had the highest MOTA. ByteTrack had the highest HOTA, and TrackTrack took longer per cached update because the measured tracker path includes motion compensation.” |
| 2:40–3:20 | GT4 and GT32 figures | “GT4 had a long interruption in usable detections. GT32 had a good detection while the old track was still lost. The short-gap experiment reduced total ID switches, but did not recover either illustrated case, and HOTA fell slightly. I kept it as an opt-in experiment.” |
| 3:20–4:10 | Counting line image, count table and result clip | “On this three-second example, the annotated track centers cross the line five times. ByteTrack matches that count and OC-SORT reports four. These are image-space counts. Testing more routes and compensating for drone motion are the next research steps.” |

For the live sequence, use the coordinates 0.49,0.31,0.49,0.50 and the supplied input MP4. Do not record credentials or the login file. For an offline fallback, play the already generated result, then show the traffic JSON or the count table.
