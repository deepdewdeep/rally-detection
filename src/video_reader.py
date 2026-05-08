from moviepy import VideoFileClip
import cv2

class VideoStreamReader:

    def __init__(self, video_path, sample_fps=None):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            raise IOError(f"Cannot open video {video_path}")

        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Robust FPS calculation
        cv2_fps = self.cap.get(cv2.CAP_PROP_FPS)
        try:
            from moviepy import VideoFileClip
            clip = VideoFileClip(video_path)
            duration = clip.duration
            clip.close()
            if duration > 0 and self.total_frames > 0:
                self.original_fps = self.total_frames / duration
            else:
                self.original_fps = cv2_fps or 30.0
        except Exception:
            self.original_fps = cv2_fps or 30.0

        self.sample_fps = sample_fps if sample_fps else self.original_fps
        self.frame_skip = max(1, int(self.original_fps / self.sample_fps))


    def get_metadata(self):
        return {
            "fps": self.original_fps,
            "width": self.width,
            "height": self.height,
            "total_frames": self.total_frames,
            "sample_fps": self.sample_fps
        }

    def stream(self):
        frame_idx = 0
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            if frame_idx % self.frame_skip == 0:
                yield frame_idx, frame

            frame_idx += 1

    def release(self):
        self.cap.release()
