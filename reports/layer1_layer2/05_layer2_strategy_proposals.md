# 05. Layer 2 Strategy Proposals

## Objective
Build an explainable tennis activity scoring layer. It should compute time-window-based activity scores and export three candidate modes (conservative, medium, aggressive).

## Strategies

### Strategy 1: Simple Weighted Score
- **Description**: Calculate a single `activity_score` for each window using a weighted sum of person presence, ball count, racket count, and simple motion. Apply thresholds to determine the final mode (conservative, medium, aggressive).
- **Pros**: Very easy to implement and understand.
- **Cons**: A single score might conflate distinct signals (e.g., high motion vs. ball presence), making it harder to distinguish "safe to ignore" from "low activity but keep."

### Strategy 2: Rule-Based Score with Temporal Smoothing
- **Description**: Define strict rules for each score. For example, `ball_evidence_score` is 1.0 if a ball is seen in the window, 0.0 otherwise. Apply moving averages to smooth the scores over time. Generate candidate modes based on combinations of these smoothed boolean flags.
- **Pros**: Highly interpretable. Easy to trace exactly why a segment was classified a certain way.
- **Cons**: Can be brittle if the underlying detections are noisy or sporadic (which they are for small, fast tennis balls).

### Strategy 3: Two-Score Model (activity_score and safe_ignore_score) (Recommended)
- **Description**: Compute independent components (`person_presence_score`, `ball_evidence_score`, `racket_evidence_score`, `pose_motion_score`). Then compute two distinct top-level scores:
  - `activity_score`: Driven heavily by person presence, ball presence, and racket presence.
  - `safe_ignore_score`: Increases slowly when no person, no ball, no racket, and no motion are observed over a sustained period. Ball/racket absence only *weakly* increases this score.
  - Use these two scores to define the candidate modes (conservative keeps almost everything unless `safe_ignore_score` is very high; aggressive cuts aggressively based on low `activity_score`).
- **Pros**: Directly addresses the project's core philosophy (focusing on "safe to ignore" rather than just "is this a rally"). Provides a nuanced, explainable output.
- **Cons**: Requires careful tuning of the score combinations.
