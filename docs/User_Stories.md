# User Stories

Confirmed story wording: 1A, 2B, 3A, 4A, 5A. The criteria below define sprint completion.

## Story 1 — Recover Identity After Occlusion

As a transportation analyst, I want a vehicle that reappears after temporary occlusion to be re-associated with its original track, so that one physical vehicle is represented by one continuous trajectory.

### Acceptance Criteria
- The evaluation records whether the original track identity is restored after each selected occlusion event.
- Re-association performance is reported separately for selected occlusion events rather than only through overall detection accuracy.

---

## Story 2 — Handle Motion Changes During Occlusion

As a traffic analyst, I want recovery results separated by motion conditions so that I know when vehicle trajectories are unreliable.

### Acceptance Criteria
- The event manifest labels steady motion, observable turning or speed change, and unknown motion; it records the number of events in each group.
- Results include per-group recovery counts and denominators. If a required group has no usable cases, the report marks this story incomplete and explains the data limitation.

---

## Story 3 — Compare Motion-Based Re-Association Strategies

As a researcher, I want to compare different ways of using motion information during re-association, so that I can determine when a simple constant-velocity model is sufficient and when additional motion history is useful.

### Acceptance Criteria
- The comparison includes a constant-velocity baseline.
- At least one observation-centric alternative is evaluated.
- An additional history-based method is an extension goal, not a condition for completing this sprint.
- SORT and OC-SORT use the same cached detections and evaluation sequences; the report lists tracker settings and remaining pipeline differences.

---

## Story 4 — Measure Identity Consistency

As a researcher, I want the evaluation to include identity-sensitive tracking metrics, so that improvements or failures in re-association are not hidden by frame-level detection accuracy.

### Acceptance Criteria
- The report includes identity switches and IDF1 for both trackers, with evaluation settings and the exact run command.
- HOTA is optional. If mandatory metrics cannot be computed, the report records the blocker and marks this story incomplete rather than treating event-only results as completion.
- Event-level records include whether the original identity was restored after occlusion.

---

## Story 5 — Understand Failure Conditions

As a researcher, I want to know the conditions under which each motion-based re-association strategy succeeds or fails, so that conclusions are tied to observable cases instead of unsupported claims of general improvement.

### Acceptance Criteria
- Each eligible event records frame boundaries, gap duration, ground-truth ID, pre/post predicted IDs, and its recovery outcome.
- Motion change is recorded when observable.
- The presence of competing nearby detections is recorded.
- The report links at least one failed or ambiguous case to annotated frames and its event record; it includes a successful recovery example if one is observed.
- Negative or mixed findings are reported rather than omitted.