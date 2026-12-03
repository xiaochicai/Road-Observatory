# Final acceptance

## Verified on the local Windows environment

The current platform sources were copied into an isolated launch directory. The normal launcher and an isolated MariaDB task store were used with the existing Python environment. Chrome opened directly on the current no-login dashboard. The HTTP test used the updated build without a login session.

Four independent multipart uploads of a 90-frame, 30 fps UAVDT clip ran in order as ByteTrack, OC-SORT, TrackTrack, and ByteTrack. Each task exposed queued, running, encoding and completed states and reached 100%. Each downloaded H.264 result decoded all 90 frames. Each file request for video playback support returned HTTP 206 for a 1,024-byte range. The raw and standard CSVs, summary JSON, traffic JSON, trajectory points, and trajectory summaries all downloaded. A malformed MP4 received a clear 400 response. Both ByteTrack legacy CSVs were byte-identical.

| Tracker | Standard track rows | Different IDs |
| --- | ---: | ---: |
| ByteTrack | 2,825 | 59 |
| OC-SORT | 2,310 | 64 |
| TrackTrack | 627 | 10 |

The supplied Web demo uses ByteTrack and the configured line (0.49, 0.31) → (0.49, 0.50). Its downloaded traffic JSON reports five crossings. The benchmark, GT counting comparison and variant analysis are traceable to the manifests and evidence files. The research unit tests, traffic unit checks, and frontend JavaScript syntax check passed.

## Acceptance still open

- Chrome dashboard entry passed. Browser file selection, click-through and in-page playback are still open. The HTTP and file-decode tests above cover the underlying routes and media.
- A clean Windows machine package installation was not independently exercised. Current launch uses installed Python, CUDA packages and the portable MariaDB bundle. Follow the repository setup instructions for a fresh machine.
- The asset package supplies report, figures, a working demo and a 4:10 English outline. It includes neither a printed poster nor a submitted recording.

## Reproduce the demonstration

From the Platform directory, run `start.cmd` and open `http://127.0.0.1:8765`. Upload `prensentation/final/demo/input.mp4` from the research root, select YOLO11s and ByteTrack, and enter `0.49,0.31,0.49,0.50` in the counting line field. On completion the result page provides video playback, a direction table, and downloads. The supplied result video is a fallback for the demo.
