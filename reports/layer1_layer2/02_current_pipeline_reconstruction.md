# 02. Current Pipeline Reconstruction Report

## Overview
The existing script (`google_collab_notebook_cell.py`) runs a frame-by-frame analysis using MediaPipe for human pose estimation and YOLO for object detection (ball, racket).

## Pipeline Steps
1. **Initialization**:
   - Downloads MediaPipe model (`pose_landmarker_full.task`) if not present.
   - Loads YOLO model (`best (2).pt`) on GPU or CPU.
   - Initializes MediaPipe PoseLandmarker on CPU to prevent EGL/GPU initialization errors in Colab environments.
2. **Video Reading**:
   - Opens the input video using OpenCV (`cv2.VideoCapture`).
   - Retrieves basic metadata (FPS, width, height, total frames).
   - Initializes a temporary output video writer.
3. **Frame Processing Loop**:
   - Iterates through each frame.
   - **YOLO Inference**: Predicts objects with confidence > 0.25. Plots the results directly on the frame (`yolo_results[0].plot()`).
   - **MediaPipe Inference**: Converts the frame to RGB and creates a MediaPipe Image. Runs `detect_for_video` using the frame timestamp.
   - **Visualization**: Draws specific pose connections (skeleton) and computes an asymmetric bounding box enclosing visible keypoints (with specific padding: `BBOX_PADDING_GENERAL = 12`, `TOP_BBOX_PADDING = 40`), drawing it on the frame.
   - Writes the modified frame to the temporary video.
4. **Post-Processing**:
   - Releases video capture and writer objects.
   - Uses `ffmpeg` to transcode the temporary video into an H.264 MP4 file.
   - Deletes the temporary raw video.

## Limitations Identified
- Processes every single frame, which is computationally expensive for long videos.
- Does not aggregate statistics or produce any logical timelines/segments.
- No concept of Layer 1 (filtering out irrelevant segments) or Layer 2 (scoring activity).
- Relies heavily on visual output generation rather than metadata extraction.
