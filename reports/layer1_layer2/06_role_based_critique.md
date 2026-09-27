# 06. Role-Based Critique Report

## 1. Senior Tennis Consultant
- **Concern**: Missing pre-serve routines or between-point recovery.
- **Failure Mode**: Cutting out the 10 seconds before a serve because there is no fast motion or ball.
- **Mitigation**: Layer 1 marks "person present idle" as `KEEP`. Layer 2 conservative mode prioritizes person presence.
- **Acceptable**: Yes.

## 2. Senior Computer Vision Consultant
- **Concern**: Motion blur making the ball invisible during fast rallies.
- **Failure Mode**: Ball detector fails, leading to false negatives for active rallies.
- **Mitigation**: Layer 1 does not use missing ball as strong evidence to remove. Layer 2 `safe_ignore_score` is only weakly affected by missing balls.
- **Acceptable**: Yes.

## 3. Senior Machine Learning Consultant
- **Concern**: YOLO misclassifying objects or having overlapping noisy classes.
- **Failure Mode**: "object" or "overlap" classes triggering false activity.
- **Mitigation**: Class mapping audit normalizes classes into strict semantic groups (BALL, RACKET). Ambiguous classes are ignored.
- **Acceptable**: Yes.

## 4. Senior YOLO Consultant
- **Concern**: Small object detection (tennis ball) is notoriously unreliable on back-court cameras without specialized slicing/tracking.
- **Failure Mode**: YOLO misses the ball 80% of the time.
- **Mitigation**: The system is explicitly designed *not* to rely on continuous ball detection. A single ball detection strongly boosts `activity_score`, but missing it does not trigger deletion.
- **Acceptable**: Yes.

## 5. Senior MediaPipe Consultant
- **Concern**: Far player is too small for MediaPipe; near player might be truncated.
- **Failure Mode**: MediaPipe returns empty poses.
- **Mitigation**: Do not depend on the far player. Use large patience windows (e.g., 5-10 seconds) before declaring the near player "absent".
- **Acceptable**: Yes.

## 6. Senior Google Colab Consultant
- **Concern**: OOM errors or GPU initialization issues on Colab instances.
- **Failure Mode**: Session crashes on a 1-hour video.
- **Mitigation**: Force MediaPipe to CPU. Process video in a streaming fashion. Do not buffer frames. Save outputs to CSV/JSON instead of full video.
- **Acceptable**: Yes.

## 7. Senior Probabilistic Modeling Consultant
- **Concern**: Binary decision boundaries are brittle.
- **Failure Mode**: Score fluctuates around a threshold, creating dozens of micro-segments.
- **Mitigation**: Use temporal smoothing (moving averages over time windows) and small gap merging.
- **Acceptable**: Yes.

## 8. Senior Statistical Modeling Consultant
- **Concern**: Conflating different types of evidence.
- **Failure Mode**: A high motion score masking a lack of human presence.
- **Mitigation**: Compute separate `activity_score` and `safe_ignore_score`. They are not just inverses of each other.
- **Acceptable**: Yes.

## 9. Senior Landmark Time Series Consultant
- **Concern**: Jittery MediaPipe landmarks creating false motion.
- **Failure Mode**: Idle player jitter interpreted as a rally.
- **Mitigation**: Compute simple, robust landmark motion (e.g., body center movement or wrist movement) with a minimum distance threshold to ignore jitter.
- **Acceptable**: Yes.

## 10. Senior Video Processing Consultant
- **Concern**: Decoding long videos is slow; saving huge intermediate files fills up disk.
- **Failure Mode**: Disk full error or extremely slow processing.
- **Mitigation**: Avoid writing temporary full-resolution videos unless explicitly asked via a debug flag. Stream metadata directly to disk.
- **Acceptable**: Yes.

## 11. Senior Data Scientist for YOLO YAML and Class Mapping
- **Concern**: Hardcoding class IDs breaks when models are retrained.
- **Failure Mode**: Ball ID changes from 1 to 5, and the system starts tracking human heads instead.
- **Mitigation**: Read the YAML/Model names and map them to standard semantic groups dynamically.
- **Acceptable**: Yes.

## 12. Uncle Bob Clean Code Reviewer
- **Concern**: A massive single monolithic script.
- **Failure Mode**: Unmaintainable spaghetti code.
- **Mitigation**: Break implementation into modular Python files (`src/video_reader.py`, `src/layer1_segmenter.py`, etc.) orchestrated by a main runner.
- **Acceptable**: Yes.

## 13. Devil’s Advocate Reviewer
- **Concern**: You say "conservative", but users will just use "aggressive" to get results faster and complain when things are missing.
- **Failure Mode**: Users trust the system too much.
- **Mitigation**: Name the default output "conservative". Clearly label the others "candidate" and document that they are for comparison only.
- **Acceptable**: Yes.

## 14. Senior Jupyter Notebook Expert
- **Concern**: The notebook is not valid JSON, or cells are not ordered to run independently causing execution crashes in a fresh Colab session.
- **Failure Mode**: The file `layer1_layer2_colab_runner.ipynb` cannot be opened or parsed by Jupyter/Colab.
- **Mitigation**: Syntactically validate the JSON structure of the `.ipynb` file and test programmatic loading using standard JSON parsers or `nbformat` to verify it is fully runnable.
- **Acceptable**: Yes.
