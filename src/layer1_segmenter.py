class Layer1Segmenter:
    def __init__(self, sustained_absence_sec=3.0, window_size_sec=1.0):
        self.sustained_absence_threshold = int(sustained_absence_sec / window_size_sec)
        self.absence_counter = 0

    def process(self, windows):
        for window in windows:
            # Evidence definitions
            has_person = window['person_present_ratio'] > 0.1
            has_ball = window['ball_detection_count'] > 0
            has_racket = window['racket_detection_count'] > 0

            # Rescue evidence resets absence
            if has_person or has_ball or has_racket:
                self.absence_counter = 0
                window['layer1_state'] = 'KEEP'
                window['decision_reason'] = 'Positive evidence present'
            else:
                self.absence_counter += 1
                if self.absence_counter >= self.sustained_absence_threshold:
                    window['layer1_state'] = 'IGNORE'
                    window['decision_reason'] = f'Sustained absence ({self.absence_counter} windows)'
                else:
                    window['layer1_state'] = 'UNCERTAIN_KEEP'
                    window['decision_reason'] = 'Absent but below threshold'

        return self._merge_segments(windows)

    def _merge_segments(self, windows):
        if not windows:
            return []

        segments = []
        current_segment = self._create_segment(windows[0])

        for i in range(1, len(windows)):
            win = windows[i]
            if win['layer1_state'] == current_segment['state']:
                current_segment['end_time_sec'] = win['end_time_sec']
                current_segment['duration_sec'] = round(current_segment['end_time_sec'] - current_segment['start_time_sec'], 2)
            else:
                segments.append(current_segment)
                current_segment = self._create_segment(win)

        segments.append(current_segment)
        return segments

    def _create_segment(self, window):
        return {
            "start_time_sec": window['start_time_sec'],
            "end_time_sec": window['end_time_sec'],
            "duration_sec": round(window['end_time_sec'] - window['start_time_sec'], 2),
            "state": window['layer1_state'],
            "reason": window['decision_reason']
        }
