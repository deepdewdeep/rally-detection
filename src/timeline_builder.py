class TimelineBuilder:
    def __init__(self, fps, window_size_sec=1.0):
        self.fps = fps
        self.window_size_sec = window_size_sec
        self.frames_per_window = max(1, int(fps * window_size_sec))
        self.current_window_frames = []
        self.windows = []

    def add_frame_data(self, frame_idx, data):
        self.current_window_frames.append(data)
        if len(self.current_window_frames) >= self.frames_per_window:
            self._aggregate_window()

    def finalize(self):
        if len(self.current_window_frames) > 0:
            self._aggregate_window()
        return self.windows

    def _aggregate_window(self):
        if not self.current_window_frames:
            return

        window_index = len(self.windows)
        start_time = window_index * self.window_size_sec
        end_time = start_time + self.window_size_sec

        person_present_count = sum(1 for f in self.current_window_frames if f['person_present'])
        total_frames = len(self.current_window_frames)

        agg = {
            "window_index": window_index,
            "start_time_sec": round(start_time, 2),
            "end_time_sec": round(end_time, 2),
            "frame_start": self.current_window_frames[0]['frame_idx'],
            "frame_end": self.current_window_frames[-1]['frame_idx'],
            "person_present_ratio": person_present_count / total_frames if total_frames else 0.0,
            "person_detection_count": person_present_count,
            "ball_detection_count": sum(f['ball_count'] for f in self.current_window_frames),
            "racket_detection_count": sum(f['racket_count'] for f in self.current_window_frames),
            "max_ball_confidence": max((f['max_ball_conf'] for f in self.current_window_frames), default=0.0),
            "max_racket_confidence": max((f['max_racket_conf'] for f in self.current_window_frames), default=0.0),
            "pose_motion_score": max((f['motion_score'] for f in self.current_window_frames), default=0.0),
        }

        self.windows.append(agg)
        self.current_window_frames = []
