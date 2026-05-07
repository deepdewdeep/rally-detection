# 01. Repository Discovery Report

## Overview
This repository contains a tennis video analysis pipeline originally derived from a Google Colab notebook. The goal is to perform tennis ball and player analytics on long, fixed-camera tennis videos. The camera is positioned at the back of the court near eye level.

## Findings
1. **File Tree**:
   - `google_collab_notebook_cell.py`: The original Colab notebook script.
   - `data (5).yaml`: The YOLO configuration file with class names.
   - `best (2).pt`: The YOLOv8 model weights (stored in Git LFS).
   - `Test footage.mp4`, `test_video.mov`: Sample video inputs (stored in Git LFS).
   - `.gitattributes`: Specifies Git LFS tracking for `.pt`, `.mp4`, and `.mov` files.
2. **Notebook Derived Code**:
   The script `google_collab_notebook_cell.py` integrates Ultralytics YOLO (running on GPU if available) and MediaPipe Pose Landmarker (forced to CPU for Colab stability) to perform dual inference on video frames.
3. **Model Weights and Configuration**:
   - YOLO Weights: `best (2).pt` (approx. 6.5MB, YOLOv8 format).
   - YOLO Class Names: From `data (5).yaml` and loaded model weights:
     `0: Racket`, `1: ball`, `2: object`, `3: overlap`, `4: racket`, `5: tennis ball`, `6: tennis racket`
4. **Existing Tools Usage**:
   - **MediaPipe**: Uses `pose_landmarker_full.task`. Extracts pose landmarks to draw skeletal connections and calculates an asymmetric bounding box around visible landmarks.
   - **YOLO**: Uses `.predict()` with a confidence threshold of 0.25 to detect objects (balls, rackets).
5. **Memory and Runtime Risks (Long Videos)**:
   - The current code processes videos frame-by-frame, stores the entire output video using OpenCV `VideoWriter`, and then transcodes it using `ffmpeg`.
   - For long videos, saving a full uncompressed temporary video and then transcoding requires significant disk space.
   - Storing full-resolution frames or extracting too many frames at once could lead to Out-Of-Memory (OOM) errors in Colab.
6. **Git LFS**:
   - Large files are properly tracked via Git LFS as specified in `.gitattributes`. Outputs from the pipeline (like generated long videos) should ideally be streamed or down-sampled, and if they are large, they should also be tracked via LFS or excluded from version control altogether.
