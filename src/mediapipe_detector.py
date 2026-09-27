import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2

class MediaPipeDetector:
    def __init__(self, model_path="pose_landmarker_full.task", visibility_threshold=0.5):
        self.visibility_threshold = visibility_threshold
        # Force CPU to avoid EGL/GPU initialization errors in Colab
        base_options = python.BaseOptions(model_asset_path=model_path, delegate=python.BaseOptions.Delegate.CPU)
        mp_options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1 # We mostly care about the near player
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(mp_options)

    def detect(self, frame, timestamp_ms):
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        result = self.landmarker.detect_for_video(mp_image, int(timestamp_ms))

        is_present = False
        landmarks_out = None

        if result.pose_landmarks and len(result.pose_landmarks) > 0:
            # Check if we have enough visible landmarks (e.g., body/shoulders) to confidently say a person is present
            landmarks = result.pose_landmarks[0]
            visible_count = sum(1 for lm in landmarks if lm.visibility > self.visibility_threshold)
            # Minimum required visible landmarks to consider the person present
            if visible_count > 5:
                is_present = True
                landmarks_out = landmarks

        return {
            "person_present": is_present,
            "landmarks": landmarks_out
        }

    def close(self):
        self.landmarker.close()
