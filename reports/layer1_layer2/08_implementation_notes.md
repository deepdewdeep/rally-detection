# 08. Implementation Notes

## Architecture Overview
The solution is modularized into distinct Python files under `src/`.
- `video_reader.py`: Handles streaming video frame generation with optional FPS subsampling.
- `class_mapper.py`: Resolves YOLO yaml names to standard `BALL_GROUP`, `RACKET_GROUP`, etc.
- `layer1_segmenter.py`: State machine for `KEEP`, `UNCERTAIN_KEEP`, `IGNORE`. Resets its internal counters instantly if rescue evidence (ball/racket) is observed.
- `layer2_activity_scorer.py`: Calculates independent scores and extracts "conservative" segments based on safe_ignore thresholds.
- `run_layer1_layer2.py`: The orchestrator script.

## MediaPipe Considerations
MediaPipe is forced to run on CPU to avoid complex GPU container issues common in headless Colab environments.

## Visualizations
Matplotlib generates the score over time plots.
