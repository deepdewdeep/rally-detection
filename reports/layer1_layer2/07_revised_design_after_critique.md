# 07. Revised Design After Critique

## Overview
Based on the role-based critiques, the proposed Layer 1 State Machine and Layer 2 Two-Score Strategy will be implemented. The design is explicitly optimized for safety (preventing false negatives) and memory efficiency (streaming processing).

## Architecture
1. **Streaming Processing**: Read video frames, pass through YOLO/MediaPipe, immediately compute window statistics, and discard the frame.
2. **Modular Code**: Split logic into `config_loader`, `video_reader`, `detectors`, `scorers`, and `exporters`.
3. **Layer 1 State Machine**:
   - Primary signal: Near player presence (MediaPipe).
   - Sustained absence threshold (e.g., 3-5 seconds).
   - Rescue evidence: Any YOLO ball or racket detection resets absence counters.
   - States: `KEEP`, `UNCERTAIN_KEEP`, `IGNORE`.
4. **Layer 2 Dual Scores**:
   - `activity_score`: Fused from person presence, object presence, and robust pose motion.
   - `safe_ignore_score`: Slowly accumulates only when *all* signals (person, objects, motion) are absent for sustained periods.

## Assumption Attack (AS5)
### A1. MediaPipe missing means player absent
- **Attack**: MediaPipe frequently drops the pose if the player is crouching, partially occluded by the net, or blending into the background.
- **Mitigation**: We use a large "patience window". A player must be missing for multiple consecutive seconds before the system even considers them absent.

### A2. Ball missing means no rally
- **Attack**: The tennis ball is small, moves fast (motion blur), and is frequently occluded by the racket or player body. YOLO will miss it constantly.
- **Mitigation**: Missing the ball is *never* treated as strong evidence to delete a segment. It only slightly increases the `safe_ignore_score`. A single detected ball, however, strongly rescues a segment.

### A3. Racket missing means no tennis activity
- **Attack**: Rackets are thin and swing fast, often appearing as blurs or hidden behind the player's torso.
- **Mitigation**: Similar to the ball, missing the racket does not trigger deletion. Racket presence is treated as a positive bonus, not a baseline requirement.

### A4. Layer 2 score is safe enough for automatic deletion
- **Attack**: Activity scores fluctuate. A low activity score during a slow lob or a player waiting for a serve might dip below a threshold.
- **Mitigation**: Layer 2 does not delete video by default. It outputs "candidate modes" (conservative, medium, aggressive). The default "conservative" mode requires the `safe_ignore_score` to be extremely high before suggesting removal.

### A5. Short video success means long video success
- **Attack**: A 10-second test video fits in RAM and takes 30 seconds to process. A 1-hour video will crash Colab via OOM, fill the disk with temp files, or take 24 hours.
- **Mitigation**: The system is redesigned to process streams. Frames are not accumulated in lists. Full output debug videos are optional and can be skipped or down-sampled. State is tracked via tiny numeric aggregations in a timeline CSV.
