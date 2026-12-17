# Sprint 1: Motion-Based Vehicle Re-Association After Occlusion

**Owner:** Xiaochi Cai ([xiaochicai](https://github.com/xiaochicai)) · Individual project  
**Repository:** https://github.com/xiaochicai/EC601-Project

## 1. Mission and Primary User

For traffic analysts who need continuous vehicle tracks from UAV video, this project is a re-association study that evaluates identity recovery after occlusion using observation-based motion cues, unlike a constant-velocity baseline.

This working mission keeps the original research focus; the wording is shorter, not a change in direction. The baseline is an experimental alternative; current user practice is unverified. The primary user is a transportation analyst reviewing a temporary road survey without permanent cameras. They need one physical vehicle to retain one identity so fragmented tracks do not inflate counts or distort trajectories. This sprint studies offline RGB video analysis, without drone control or personal identification.

## 2. Top Five User Stories

All stories are owned by Xiaochi Cai. Each must become an assigned GitHub issue on a Projects board with **To do / Doing / Done** columns. The board and issues are pending; this document does not substitute for them.

| Story | Acceptance criteria for this sprint |
|---|---|
| As a transportation analyst, I want a vehicle that reappears after temporary occlusion to be re-associated with its original track, so that one physical vehicle is represented by one continuous trajectory. | Record each eligible event's GT ID, frame boundaries, pre/post predicted IDs, outcome, and recovery-rate denominator. |
| As a traffic analyst, I want recovery results separated by motion conditions so that I know when vehicle trajectories are unreliable. | Label motion groups and unknown cases; report per-group counts and recovery rates. Missing required groups remain incomplete, with reasons. |
| As a researcher, I want to compare different ways of using motion information during re-association, so that I can determine when a simple constant-velocity model is sufficient and when additional motion history is useful. | Run SORT and OC-SORT on identical cached detections and sequences; record settings and differences. Additional history methods are extensions. |
| As a researcher, I want the evaluation to include identity-sensitive tracking metrics, so that improvements or failures in re-association are not hidden by frame-level detection accuracy. | Report ID switches, IDF1, and event recovery for both trackers, with settings/run commands. HOTA is optional; missing mandatory metrics mean incomplete. |
| As a researcher, I want to know the conditions under which each motion-based re-association strategy succeeds or fails, so that conclusions are tied to observable cases instead of unsupported claims of general improvement. | Record gap duration, motion/competition/unknown labels; show at least one failed or ambiguous case with linked evidence and a success if observed. |

The previously proposed additional history-based method is an extension, outside the minimum sprint commitment.

## 3. Data, Feasibility, and Tooling

**Primary candidate:** [UAVDT](https://sites.google.com/view/daweidu/projects/uavdt), using UAVDT-Benchmark-M, DET/MOT annotations and toolkit, and sequence attributes. Prioritize low-altitude (10–30 m) road sequences. [VisDrone-MOT](https://github.com/VisDrone/VisDrone-Dataset) is a secondary dataset for a later transfer check.

**Current evidence:** Extracted data load successfully: 50 sequences, 40,735 frames, and 18 low-altitude sequences (10 train). A script parses vehicle IDs and occlusion annotations and produces a ground-truth preview for M1306. There are 86 low-altitude annotation-gap candidates, not yet confirmed natural occlusions. See `docs/FEASIBILITY.md`. Hardware inspection confirmed an RTX 3060 with 12 GB VRAM and i7-9700K; approximately 500 GB storage is available according to the owner. GPU inference and both preliminary trackers have been verified on 600 frames. Training throughput remains unverified because no fine-tuning has been performed.

**First feasibility test:** Annotation loading and visualization passed. A pretrained YOLO11s pipeline now runs on 600 frames of M1306 with ByteTrack and OC-SORT sharing cached detections (see `docs/DEMO.md`). This preliminary demo does not replace the SORT baseline or establish recovery performance. Manually inspect candidate events next. Keep bulk data outside Git; model fine-tuning and formal evaluation remain pending.

| Tool/resource | Reason for use |
|---|---|
| Python with supporting libraries and pytest | Data preparation, analysis, visualization, and checks of annotation conversion and event statistics. |
| PyTorch and Ultralytics YOLO | GPU vehicle detection and optional fine-tuning of a small pretrained model. |
| SORT and OC-SORT | Constant-velocity baseline and observation-centric comparison with fixed detections. |
| TrackEval plus an event-analysis script | Standard identity metrics and explicit recovery outcomes. |
| GitHub Issues/Projects | Assigned tasks, progress, and version control. |
| Local desktop | Main training/inference platform; SCC CPU is optional support. The laptop is excluded. |

No paid model API is required for the experimental pipeline. Pin validated versions in a dependency file; add `.env.example` only if credentials are required. Use branches and pull requests rather than direct changes to main. Because this is an individual project, teammate review and an independent clean-clone check remain course requirements to clarify with the instructor, not completed steps.

## 4. Assumptions, First Test, and Pivot

1. **Highest risk:** Selected sequences contain identifiable temporary occlusions with usable identity labels before and after the gap. Inspect this first; a disappearance alone is not proof of occlusion.
2. SORT exhibits measurable identity-recovery difficulty in at least some selected events. Run the baseline before choosing an improvement claim.
3. Motion association can be compared while holding detections and evaluation data fixed. Cache detections and document remaining tracker differences.
4. Motion cues resolve some events despite nearby vehicles and camera movement. Record these conditions rather than assume motion-only recovery always works.
5. Available compute and evaluation tools support a reproducible small experiment. Verify with a short inference/training trial and metric check.

**Pivot line:** We change the data source if the inspected sequences do not support reliable natural-occlusion evaluation. If an alternative is also unsuitable, use controlled detection removal on visible trajectories and explicitly report it as observation-gap recovery, separately from natural occlusion. If SORT shows no relevant failures, revise event selection or report that finding without claiming improvement.

## 5. Evaluation and Demo

Compare **SORT versus OC-SORT** using the same detector checkpoint, cached boxes/scores, sequences, and evaluation protocol. Fine-tune YOLO only if detection quality requires it; do not attribute detector changes to tracker improvements. Preserve sequence-level splits: reserve training-only sequences for detector validation, and do not tune on held-out evaluation sequences.

Aim initially for **20–30 manually checked events**, subject to data suitability; report the actual denominator. Each event must have a ground-truth vehicle identity identifiable on both sides and evidence of temporary occlusion. Exclude scene exits or ambiguous identities with reasons. Distinguish partial visibility from complete detection gaps.

**Proposed recovery rule:** Match predictions to ground truth by one-to-one IoU matching at 0.5. Establish the pre-gap predicted ID from the last five visible frames, requiring at least three consistent matches. In the first five visible frames after reappearance, require at least three matches to that ID and no assignment of that ID to another ground-truth vehicle in the window. Count events without a stable pre-gap ID separately; report their frequency and pipeline recovery over all eligible events as well as conditional recovery. Freeze this rule after a development-sequence check and before comparing held-out results.

Report recovery counts/rates, ID switches, IDF1, and representative failures; add HOTA if operational. Group by gap duration and observable motion/competition where sample sizes permit. This is an exploratory comparison, not a promised performance gain.

**Demo sentence:** At the end of two weeks, we will demonstrate an end-to-end YOLO-based vehicle tracking pipeline on selected low-altitude UAV road sequences and compare SORT with OC-SORT using annotated videos and event-level identity recovery results after temporary occlusion.

## 6. Two-Week Schedule

| Period | Work and checkpoint |
|---|---|
| Week 1: preparation | Define scope, stories, literature, and evaluation; download data; verify a loader and suitable events; prepare environment and board. These are planned outputs, and unfinished checks carry into Week 2. |
| Week 2, Mon–Tue | Finish feasibility checks; run pretrained YOLO and a short fine-tuning trial if needed; integrate SORT and save baseline outputs. |
| Week 2, Wed–Thu | Integrate OC-SORT; compare fixed detections. Thursday: resolve blockers and freeze scope/configurations. |
| Week 2, Fri–Sat | Evaluate metrics/events, inspect failures, and prepare report and demo. |
| Week 2, Sunday | Report results, limitations, and next steps; update repository and board. |

Minimum: one dataset, two trackers, recovery statistics, and visual examples. If fine-tuning is infeasible, use the same pretrained detector for both trackers and report the limitation. A second dataset and recent-paper modules are extensions.

## 7. Related Work

1. [SORT, Bewley et al., 2016](https://arxiv.org/abs/1602.00763): Kalman filtering and assignment provide our efficient baseline; we test recovery when its motion assumptions fail.
2. [OC-SORT, Cao et al., CVPR 2023](https://arxiv.org/abs/2203.14360): Observation-centric updates address nonlinear motion and occlusion; we examine event-level behavior in UAV road scenes.
3. [ByteTrack, Zhang et al., ECCV 2022](https://arxiv.org/abs/2110.06864): Low-confidence detection association preserves tracks; our analysis distinguishes weak detections from complete gaps.
4. [UAVDT, Du et al., ECCV 2018](https://arxiv.org/abs/1804.00518): Vehicle tracking data include altitude/scene attributes; we select low-altitude events for a focused comparison.
5. [HOTA, Luiten et al., IJCV 2021](https://arxiv.org/abs/2009.07736): Balances detection and association evaluation; event-level recovery complements aggregate scores.
6. [SocialTrack, Tao et al., 2025 preprint](https://arxiv.org/abs/2508.12777v1): Adaptive motion, group compensation, and trajectory memory motivate a later isolated history-module experiment.
7. [Basketball-SORT, Hu et al., 2024 preprint](https://arxiv.org/abs/2406.19655v1): Trajectories and scene constraints aid recovery; road transfer requires reassessing sports-specific assumptions.
8. [MotionTrack, Zhang et al., 2023 preprint](https://arxiv.org/abs/2306.17000v1): Historical features support transformer association; LiDAR-camera requirements differ from our RGB-only setting.
9. [MOT survey, Adžemović, 2025 preprint](https://arxiv.org/abs/2506.13457v1): Organizes methods and domain differences; our narrower study controls detections and examines occlusion recovery.

## 8. Potential Harm

Incorrect recovery can double-count vehicles or merge trajectories, misleading traffic analysts about flow and safety.
Persistent vehicle surveillance could link trajectories to individuals; this project uses benchmark tracks without personal identification.
Report uncertainty and failures, and require human review before any operational use.

## 9. Remaining Submission Items

See `TEAM.md` and `docs/FACULTY.md`. Before submission: complete the feasibility evidence, commit environment/run instructions, create the assigned issue board and link it from README, invite the TA and verify staff access, and complete the two-different-model cross-review log with chat links and an actual plan change. The AI review has not yet been performed. Confirm the deadline from the course platform; the slide deck specifies only “due in one week.”
