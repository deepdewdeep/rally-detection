import os

class Visualizer:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def plot_scores(self, timeline_windows, filename):
        # We will attempt to import matplotlib, but fail gracefully if not available
        try:
            import matplotlib.pyplot as plt

            times = [w['start_time_sec'] for w in timeline_windows]
            act_scores = [w.get('activity_score', 0) for w in timeline_windows]
            safe_scores = [w.get('safe_ignore_score', 0) for w in timeline_windows]

            plt.figure(figsize=(12, 6))
            plt.plot(times, act_scores, label='Activity Score', color='blue')
            plt.plot(times, safe_scores, label='Safe Ignore Score', color='red', linestyle='--')
            plt.title('Layer 2 Scores Over Time')
            plt.xlabel('Time (sec)')
            plt.ylabel('Score')
            plt.legend()
            plt.grid(True)
            plt.tight_layout()

            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath)
            plt.close()
        except ImportError:
            print("matplotlib not installed, skipping plot generation.")
