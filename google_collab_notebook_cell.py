!pip install -q mediapipe opencv-python pandas ultralytics

import cv2
import os
import json
import subprocess
import numpy as np
import torch
from pathlib import Path
from ultralytics import YOLO
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from tqdm import tqdm

# =========================================================
# DUAL ANNOTATOR v4.3: YOLO (GPU) + MediaPipe (CPU Stable)
# =========================================================

# GPU Check for YOLO
device = '0' if torch.cuda.is_available() else 'cpu'
print(f"YOLO will use: {'GPU (cuda:0)' if device == '0' else 'CPU'}")

# 1. Config & Paths
INPUT_VIDEO = '/content/drive/MyDrive/TrackNet_Tennis/Racket ball detection/Test footage.mp4'
YOLO_MODEL_PATH = '/content/drive/MyDrive/TrackNet_Tennis/Racket ball detection/Yolo26segrun/runs/segment/train/weights/best.pt'
MP_MODEL_PATH = 'pose_landmarker_full.task'
OUTPUT_DIR = '/content/drive/MyDrive/TrackNet_Tennis/Combined_Outputs_Long_Video'

os.makedirs(OUTPUT_DIR, exist_ok=True)
base_name = Path(INPUT_VIDEO).stem
FINAL_COMBINED_VIDEO = os.path.join(OUTPUT_DIR, f"{base_name}_pose_yolo_combined_v4.mp4")
TEMP_RAW = "combined_temp_v4.mp4"

# 2. Setup Constants
VISIBILITY_THRESHOLD = 0.5
BBOX_PADDING_GENERAL = 12
TOP_BBOX_PADDING = 40

POSE_CONNECTIONS = [
    (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21), (17, 19),
    (12, 14), (14, 16), (16, 18), (16, 20), (16, 22), (18, 20), (11, 23),
    (12, 24), (23, 24), (23, 25), (24, 26), (25, 27), (26, 28), (27, 29),
    (28, 30), (29, 31), (30, 32), (27, 31), (28, 32)
]

# 3. Helper Functions
def compute_asymmetric_bbox(landmarks, w, h):
    xs = [lm.x * w for lm in landmarks if lm.visibility > VISIBILITY_THRESHOLD]
    ys = [lm.y * h for lm in landmarks if lm.visibility > VISIBILITY_THRESHOLD]
    if not xs: return None
    x1, y1, x2, y2 = min(xs), min(ys), max(xs), max(ys)
    return {
        "x1": int(max(0, x1 - BBOX_PADDING_GENERAL)),
        "y1": int(max(0, y1 - TOP_BBOX_PADDING)),
        "x2": int(min(w - 1, x2 + BBOX_PADDING_GENERAL)),
        "y2": int(min(h - 1, y2 + BBOX_PADDING_GENERAL))
    }

# 4. Initialize Models
if not os.path.exists(MP_MODEL_PATH):
    !wget -q -O pose_landmarker_full.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task

yolo_model = YOLO(YOLO_MODEL_PATH).to('cuda' if device == '0' else 'cpu')

# MediaPipe - Force CPU to avoid EGL/GPU initialization errors in Colab
print("Initializing MediaPipe on CPU for stability...")
base_options = python.BaseOptions(model_asset_path=MP_MODEL_PATH, delegate=python.BaseOptions.Delegate.CPU)
mp_options = vision.PoseLandmarkerOptions(base_options=base_options, running_mode=vision.RunningMode.VIDEO, num_poses=4)
landmarker = vision.PoseLandmarker.create_from_options(mp_options)

# 5. Processing Loop
cap = cv2.VideoCapture(INPUT_VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
writer = cv2.VideoWriter(TEMP_RAW, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))

print(f"Starting dual-inference for: {base_name}")

for frame_idx in tqdm(range(total_frames), desc="Processing"):
    ret, frame = cap.read()
    if not ret: break

    # A. YOLO (GPU)
    yolo_results = yolo_model.predict(frame, conf=0.25, verbose=False, device=device)
    frame = yolo_results[0].plot()

    # B. MediaPipe Pose (CPU)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    result = landmarker.detect_for_video(mp_image, int((frame_idx/fps)*1000))

    if result.pose_landmarks:
        for landmarks in result.pose_landmarks:
            points = {}
            for i, lm in enumerate(landmarks):
                if i > 10 and lm.visibility > VISIBILITY_THRESHOLD:
                    px, py = int(lm.x * w), int(lm.y * h)
                    points[i] = (px, py)
                    cv2.circle(frame, (px, py), 3, (0, 0, 255), -1)
            for start, end in POSE_CONNECTIONS:
                if start in points and end in points:
                    cv2.line(frame, points[start], points[end], (0, 255, 0), 2)

            bbox = compute_asymmetric_bbox(landmarks, w, h)
            if bbox:
                cv2.rectangle(frame, (bbox['x1'], bbox['y1']), (bbox['x2'], bbox['y2']), (255, 0, 0), 2)

    writer.write(frame)

cap.release()
writer.release()
landmarker.close()

# 6. Transcode
subprocess.run(["ffmpeg", "-y", "-i", TEMP_RAW, "-vcodec", "libx264", "-pix_fmt", "yuv420p", FINAL_COMBINED_VIDEO], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if os.path.exists(TEMP_RAW): os.remove(TEMP_RAW)

print(f"Finished! Combined video saved to:\n{FINAL_COMBINED_VIDEO}")