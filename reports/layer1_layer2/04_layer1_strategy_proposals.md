# 04. Layer 1 Strategy Proposals

## Objective
Build a conservative irrelevant segment remover. It should only remove sustained intervals that are very likely useless for tennis ball analytics.

## Strategies

### Strategy 1: MediaPipe-Only Conservative Absence Remover
- **Description**: Rely entirely on MediaPipe detecting a person. If no person is detected for a continuous duration (e.g., 5 seconds), mark the segment as `IGNORE`. Otherwise, mark as `KEEP`.
- **Pros**: Simple, fast, relies on the most prominent feature (the near player).
- **Cons**: Might accidentally crop out valid scenes if MediaPipe fails to detect a player (e.g., player is partially occluded or in an awkward pose), resulting in false negatives.

### Strategy 2: MediaPipe + YOLO Ball/Racket Rescue Evidence
- **Description**: Use MediaPipe as the primary signal. If the player is missing for a sustained duration, check if YOLO detects a ball or a racket. If a ball or racket is detected, "rescue" the segment and mark it as `KEEP`. Otherwise, mark as `IGNORE`.
- **Pros**: Reduces the risk of false negatives compared to Strategy 1. Utilizes existing YOLO detections.
- **Cons**: Still binary (KEEP/IGNORE). Does not handle uncertain situations gracefully.

### Strategy 3: Conservative State Machine (Recommended)
- **Description**: Implement a state machine with three states: `KEEP`, `IGNORE`, and `UNCERTAIN_KEEP`.
  - Mark as `KEEP` if near player is present OR ball evidence exists OR racket evidence exists.
  - Mark as `IGNORE` *only* when the near player is absent for a configured sustained duration AND there is no ball evidence AND no racket evidence AND optional motion evidence is low.
  - Default uncertain intervals to `UNCERTAIN_KEEP` (e.g., short gaps in detection that don't meet the sustained absence threshold).
  - Apply temporal smoothing, small gap merging, and segment padding.
- **Pros**: Safest approach. Strongly aligns with the core principle: "False negatives are dangerous. When uncertain, keep the video."
- **Cons**: Slightly more complex to implement.
