# User Stories

## Story 1 — Recover Identity After Occlusion

As a transportation analyst, I want a vehicle that reappears after temporary occlusion to be re-associated with its original track, so that one physical vehicle is represented by one continuous trajectory.

### Acceptance Criteria
- The evaluation records whether the original track identity is restored after each selected occlusion event.
- Re-association performance is reported separately for selected occlusion events rather than only through overall detection accuracy.

---

## Story 2 — Handle Motion Changes During Occlusion

As a transportation analyst, I want the tracking system to remain reliable when a vehicle accelerates, decelerates, turns, or follows a curved lane while occluded, so that hidden motion changes do not automatically cause identity fragmentation.

### Acceptance Criteria
- Test cases include approximately steady motion, acceleration/deceleration, and turning or curved-lane motion.
- Re-association results are compared across these motion regimes.

---

## Story 3 — Compare Motion-Based Re-Association Strategies

As a researcher, I want to compare different ways of using motion information during re-association, so that I can determine when a simple constant-velocity model is sufficient and when additional motion history is useful.

### Acceptance Criteria
- The comparison includes a constant-velocity baseline.
- At least one observation-centric alternative is evaluated.
- At least one history-based alternative using multiple past observations is evaluated.
- The detector and general tracking pipeline are kept fixed as much as possible across conditions.

---

## Story 4 — Measure Identity Consistency

As a researcher, I want the evaluation to include identity-sensitive tracking metrics, so that improvements or failures in re-association are not hidden by frame-level detection accuracy.

### Acceptance Criteria
- The evaluation reports identity switches where supported by the toolkit.
- IDF1 and/or HOTA are reported where supported.
- Event-level records include whether the original identity was restored after occlusion.

---

## Story 5 — Understand Failure Conditions

As a researcher, I want to know the conditions under which each motion-based re-association strategy succeeds or fails, so that conclusions are tied to observable cases instead of unsupported claims of general improvement.

### Acceptance Criteria
- Each selected occlusion records occlusion duration.
- Motion change is recorded when observable.
- The presence of competing nearby detections is recorded.
- Qualitative trajectory plots or event-level analysis are used to explain representative successes and failures.
- Negative or mixed findings are reported rather than omitted.