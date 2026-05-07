class Layer2ActivityScorer:
    def __init__(self, conservative_thresh=0.8, medium_thresh=0.5, aggressive_thresh=0.2):
        self.conservative_thresh = conservative_thresh
        self.medium_thresh = medium_thresh
        self.aggressive_thresh = aggressive_thresh
        self.safe_ignore_accumulator = 0.0

    def process(self, windows):
        for window in windows:
            # 1. Component Scores
            p_score = window['person_present_ratio']
            b_score = min(window['ball_detection_count'] * 0.5, 1.0)
            r_score = min(window['racket_detection_count'] * 0.3, 1.0)
            m_score = window['pose_motion_score']

            # 2. Top-level Activity Score
            activity_score = min((p_score * 0.6) + (b_score * 0.5) + (r_score * 0.2) + (m_score * 0.2), 1.0)

            # 3. Top-level Safe Ignore Score
            if p_score == 0 and b_score == 0 and r_score == 0 and m_score < 0.1:
                self.safe_ignore_accumulator = min(self.safe_ignore_accumulator + 0.2, 1.0)
            else:
                self.safe_ignore_accumulator = max(self.safe_ignore_accumulator - 0.5, 0.0)

            safe_ignore_score = self.safe_ignore_accumulator

            window['activity_score'] = round(activity_score, 3)
            window['safe_ignore_score'] = round(safe_ignore_score, 3)

            # Determine modes
            modes = []
            if safe_ignore_score >= self.conservative_thresh:
                modes.append('IGNORE_CONSERVATIVE')
            else:
                modes.append('KEEP_CONSERVATIVE')

            if safe_ignore_score >= self.medium_thresh:
                modes.append('IGNORE_MEDIUM')
            else:
                modes.append('KEEP_MEDIUM')

            if activity_score <= self.aggressive_thresh:
                modes.append('IGNORE_AGGRESSIVE')
            else:
                modes.append('KEEP_AGGRESSIVE')

            window['layer2_mode_label'] = ','.join(modes)

        return windows

    def extract_candidates(self, windows, mode_name):
        candidates = []
        current = None

        for w in windows:
            # For extraction, 'KEEP' means candidate
            target_label = f'KEEP_{mode_name.upper()}'
            if target_label in w.get('layer2_mode_label', '').split(','):
                if current is None:
                    current = {
                        "start_time_sec": w['start_time_sec'],
                        "end_time_sec": w['end_time_sec'],
                        "mode": mode_name,
                        "supporting_evidence_summary": f"Act: {w['activity_score']} SafeIg: {w['safe_ignore_score']}"
                    }
                else:
                    current['end_time_sec'] = w['end_time_sec']
            else:
                if current is not None:
                    current['duration_sec'] = round(current['end_time_sec'] - current['start_time_sec'], 2)
                    candidates.append(current)
                    current = None

        if current is not None:
            current['duration_sec'] = round(current['end_time_sec'] - current['start_time_sec'], 2)
            candidates.append(current)

        # Give them IDs
        for i, c in enumerate(candidates):
            c['segment_id'] = f"seg_{mode_name}_{i}"

        return candidates
