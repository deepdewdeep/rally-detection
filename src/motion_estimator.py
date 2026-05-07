import math

class MotionEstimator:
    def __init__(self):
        self.prev_center = None

    def calculate_motion(self, landmarks, width, height):
        if not landmarks:
            self.prev_center = None
            return 0.0

        # Calculate robust center (e.g., average of hips: 23, 24)
        try:
            hip_left = landmarks[23]
            hip_right = landmarks[24]

            if hip_left.visibility > 0.5 and hip_right.visibility > 0.5:
                cx = (hip_left.x + hip_right.x) / 2.0 * width
                cy = (hip_left.y + hip_right.y) / 2.0 * height

                motion = 0.0
                if self.prev_center:
                    dx = cx - self.prev_center[0]
                    dy = cy - self.prev_center[1]
                    motion = math.hypot(dx, dy)

                self.prev_center = (cx, cy)
                return min(motion / 100.0, 1.0) # Normalize loosely to 0-1 range
        except IndexError:
            pass

        self.prev_center = None
        return 0.0
