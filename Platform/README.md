# Road Observatory platform

The local web app: a Flask/Waitress backend, a MariaDB task store and a plain HTML/CSS/JS frontend. See the [main README](../README.md) for setup and usage.

| Path | Purpose |
| --- | --- |
| `backend/app.py` | REST API, task queue and result files |
| `backend/tracking_pipeline.py` | YOLO11s detection and tracker adapter shared with the research scripts |
| `backend/traffic_analytics.py` | Counting-line crossings, flow buckets and trajectory exports |
| `frontend/` | Single-page UI with English and Chinese labels |
| `launch.py`, `start.cmd`, `windows_job.py` | Start and stop the database and web server on Windows |
| `tests/` | Unit test for traffic analytics, HTTP smoke tests and the GT counting validation |
| `vendor/ultralytics/` | Vendored Ultralytics 8.4.176 (third-party, AGPL-3.0) |

- [Traffic analytics and export formats](docs/TRAFFIC_ANALYTICS.md)
- [Third-party components and licenses](docs/THIRD_PARTY.md)
