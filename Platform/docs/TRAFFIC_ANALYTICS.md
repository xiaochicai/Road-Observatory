# Traffic analytics and line-crossing validation

## Using a counting line in the web app

When creating a task, enter four normalized coordinates `x1,y1,x2,y2`. The origin is the top-left corner of the frame and each value is between 0 and 1, for example `0.49,0.31,0.49,0.50`. In the result video, a yellow arrow points to the second endpoint. Looking along the arrow, a change in the cross-product sign from negative to positive is a left-to-right crossing, and from positive to negative is right-to-left.

The task page shows crossings per direction and flow in 10-second buckets. Each bucket is converted to vehicles per minute using the time it actually covers, so the last bucket of a short clip can fluctuate. Downloads include:

| File | Contents |
| --- | --- |
| `traffic.json` | Counts, flow buckets and individual crossing events |
| `trajectory_points.csv` | Box center of every track in every frame |
| `trajectory_summary.csv` | Start time, end time, duration and observation count per track |

Tasks without a counting line keep the normal tracking outputs and downloads.

## Counting rule

- A crossing is recorded when a box center crosses the finite line segment and moves more than 4 pixels to each side (dead band), which suppresses jitter on the line.
- The event time is linearly interpolated between the observations on either side. Gaps longer than 0.5 s are not bridged.
- Each track ID is counted at most once per direction. This also limits counts for a vehicle that genuinely crosses back and forth.
- Track fragmentation, missed detections, ID switches and camera motion all affect the result. Use a fixed or stable view. Reported values are image-space crossings of the drawn segment, not calibrated road counts.

## Tests and validation

Unit tests cover both directions, jitter suppression, repeat suppression, segment endpoints, gap handling, event timing and flow buckets. From `Platform/`:

```powershell
.venv/Scripts/python.exe tests/test_traffic_analytics.py
```

Ground-truth comparison on UAVDT M1306, frames 1–90 at 30 fps, using vehicles with `mark=1` in the UAVDT MOT annotations. First generate two standardized track files from one shared detection cache (from the repository root):

```powershell
.venv/Scripts/python.exe scripts/run_demo.py --data-root C:/path/to/UAVDT --sequence M1306 --frames 90 --out results/traffic_validation_demo
```

Then, from `Platform/`, count crossings of a vertical segment for GT and both trackers:

```powershell
.venv/Scripts/python.exe tests/validate_traffic_counts.py --data-root C:/path/to/UAVDT --tracks-dir ../results/traffic_validation_demo --out results/traffic-validation
```

Road markings shift only slightly across these frames, so the segment stays valid for the clip.

| Source | Crossings | Absolute error |
| --- | ---: | ---: |
| Ground truth | 5 (5 one way, 0 the other) | — |
| ByteTrack | 5 | 0 |
| OC-SORT | 4 | 1 (20%) |

The same counting rule is applied to predicted and GT trajectories. This short clip shows that tracker choice can change a downstream count under identical detections. It is not used to infer general traffic flow or an overall tracker ranking.
