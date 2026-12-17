# Third-party components

| Component | Version | How it is used | License |
| --- | --- | --- | --- |
| [Ultralytics](https://github.com/ultralytics/ultralytics) | 8.4.176 | Vendored in `Platform/vendor/ultralytics`. Provides YOLO inference and the ByteTrack, OC-SORT and TrackTrack implementations. File headers are kept unchanged. | AGPL-3.0, see `Platform/vendor/ULTRALYTICS-LICENSE` and [ultralytics.com/license](https://www.ultralytics.com/license) |
| YOLO11s weights | v8.3.0 release asset | Pretrained COCO detector, downloaded separately to `Platform/models/yolo11s.pt`, not stored in Git | AGPL-3.0 (Ultralytics) |
| [MariaDB](https://mariadb.org/) | 11.4.5 Windows x64 ZIP | Local task database, downloaded separately to `Platform/runtime/`. Started in portable mode following the [official ZIP install guide](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/binary-packages/installing-mariadb-windows-zip-packages). The license files stay in the extracted directory. | GPL-2.0 |
| [TrackEval](https://github.com/JonathonLuiten/TrackEval) | 1.3.0 | HOTA, CLEAR and Identity metrics for the benchmark | MIT |
| Flask, Waitress, PyMySQL, imageio-ffmpeg and others | See `Platform/requirements.lock.txt` | Web server, database client and video encoding | See each package's metadata |
| [UAVDT](https://sites.google.com/view/daweidu/projects/uavdt) | — | Benchmark data, read from a local copy. The full dataset is not redistributed here. A few frames appear in figures and the demo clip. | Terms of the original dataset |

The OC-SORT and TrackTrack trackers are the existing Ultralytics implementations. This project does not claim them as new algorithms. The short-gap recovery variant in `scripts/ocsort_short_gap.py` is this project's own experimental extension.

The platform is intended for local coursework and demonstration use. Keep the license files above with the corresponding source code or binaries.
