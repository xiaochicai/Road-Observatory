# EC601 Project

## Motion-Based Vehicle Re-Association After Occlusion

This individual project investigates vehicle identity recovery after temporary occlusion in UAV road videos. It compares SORT and OC-SORT using identical YOLO detections and evaluates both aggregate identity consistency and recovery on selected occlusion events.

**Owner:** Xiaochi Cai · [xiaochicai](https://github.com/xiaochicai)  
**Contact:** xccai32@bu.edu

## Sprint 1 Materials

- [Sprint plan](SPRINT1.md): scope, user stories, feasibility, tools, evaluation, schedule, related work, and potential harm.
- [Working agreement](TEAM.md): ownership, weekly cadence, contact, and staff access status.
- [Relevant BU faculty](docs/FACULTY.md): research connections and specific questions.
- [Initial data feasibility check](docs/FEASIBILITY.md): verified inventory, annotation preview, and reproducible check commands.
- [Initial tracking demo](docs/DEMO.md): pretrained YOLO11s with ByteTrack and OC-SORT on shared detections.
- [Current Sprint 1 presentation](prensentation/EC601_Sprint1_Audience.pptx): seven slides with an embedded comparison video and actual prediction screenshots.
- [Speaker notes](docs/presentation/Speaker_Notes.md): the five-minute presentation script.

The GitHub Projects board and two-model AI review log are not yet available. Add their links here once they exist. Earlier planning documents in `docs/` are supporting materials; `SPRINT1.md` defines the current sprint scope.

## Data and Current Status

UAVDT-Benchmark-M is the selected primary data source. Download the image sequences, DET/MOT annotations and toolkit, and sequence attributes from the [official UAVDT page](https://sites.google.com/view/daweidu/projects/uavdt). Prioritize low-altitude road sequences after inspecting the attributes and identities.

The extracted dataset and annotation-check script have been verified: 50 sequences, 40,735 frames, and 18 low-altitude sequences. A 600-frame (20-second) pretrained YOLO11s demo runs on the RTX 3060 with ByteTrack and OC-SORT, using identical cached detections. See the demo report for results and reproduction. Natural-occlusion events still require manual inspection; SORT and formal evaluation are pending. No detector fine-tuning has been performed.

## Computing and Reproduction

The planned platform is a local desktop with an NVIDIA RTX 3060 (12 GB VRAM) and Intel i7-9700K. A small pretrained YOLO model will be used first; fine-tuning depends on detection quality and a short resource trial.

The demo was verified on Windows with Python 3.14, CUDA PyTorch, and the dependencies in `requirements-demo.txt`. The local `.venv` is configured for VS Code. To reproduce in a new environment:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.venv\Scripts\python.exe scripts\run_demo.py --data-root "D:/BU/601/Datasets" --frames 600
```

Place the official YOLO11s checkpoint at `models/yolo11s.pt`, or allow the framework to download it on first use. The current environment passes `pip check`; an independent clean-machine installation remains untested. Store bulk datasets locally rather than in Git. Do not commit credentials; provide `.env.example` only if credentials are needed.

## Development

Track the five user stories as assigned issues on a **To do / Doing / Done** board. Use a branch and pull request for each story. Clarify the course's teammate-review and independent reproduction requirements for this individual project with the instructor.

## Confirmed Definition

For traffic analysts who need continuous vehicle tracks from UAV video, this project is a re-association study that evaluates identity recovery after occlusion using observation-based motion cues, unlike a constant-velocity baseline.

The current wording preserves the original research direction. The five canonical user stories are in [User_Stories.md](docs/User_Stories.md); SPRINT1.md uses the same wording and sprint criteria. The presentation shows stories 1, 3, and 5. Historical decks in `prensentation/archive/` are not current submission versions.
