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

The GitHub Projects board and two-model AI review log are not yet available. Add their links here once they exist. Earlier planning documents in `docs/` are supporting materials; `SPRINT1.md` defines the current sprint scope.

## Data and Current Status

UAVDT-Benchmark-M is the selected primary data source. Download the image sequences, DET/MOT annotations and toolkit, and sequence attributes from the [official UAVDT page](https://sites.google.com/view/daweidu/projects/uavdt). Prioritize low-altitude road sequences after inspecting the attributes and identities.

The extracted dataset and annotation-check script have been verified: 50 sequences, 40,735 frames, and 18 low-altitude sequences. See the feasibility check for commands and outputs. Natural-occlusion events still require manual inspection. The YOLO/tracker pipeline and evaluation integration have not yet been verified.

## Computing and Reproduction

The planned platform is a local desktop with an NVIDIA RTX 3060 (12 GB VRAM) and Intel i7-9700K. A small pretrained YOLO model will be used first; fine-tuning depends on detection quality and a short resource trial.

Commit a validated dependency file, data preparation instructions, and exact commands with the first runnable implementation. Store bulk datasets locally rather than in Git, and document the expected paths and outputs. Do not commit credentials; provide `.env.example` only if credentials are needed.

## Development

Track the five user stories as assigned issues on a **To do / Doing / Done** board. Use a branch and pull request for each story. Clarify the course's teammate-review and independent reproduction requirements for this individual project with the instructor.
