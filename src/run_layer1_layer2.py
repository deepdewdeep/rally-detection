import argparse
import os
import json
from tqdm import tqdm
from config_loader import load_config
from video_reader import VideoStreamReader
from class_mapper import ClassMapper
from yolo_detector import YOLODetector
from mediapipe_detector import MediaPipeDetector
from motion_estimator import MotionEstimator
from timeline_builder import TimelineBuilder
from layer1_segmenter import Layer1Segmenter
from layer2_activity_scorer import Layer2ActivityScorer
from exporter import Exporter
from visualizer import Visualizer

def main():
    parser = argparse.ArgumentParser(description="Layer 1 and Layer 2 Tennis Video Processing")
    parser.add_argument("--config", required=True, help="Path to config file")
    args = parser.parse_args()

    # 1. Load config
    config = load_config(args.config)
    output_dir = config.get("output_dir", "outputs/layer1_layer2")

    # 2. Setup Exporter & Visualizer
    exporter = Exporter(output_dir)
    visualizer = Visualizer(output_dir)

    # 3. Setup Readers and Models
    video_reader = VideoStreamReader(config["video_path"], sample_fps=config.get("sample_fps", 30))
    metadata = video_reader.get_metadata()
    print(f"Video Metadata: {metadata}")

    class_mapper = ClassMapper(yaml_names=config.get("yaml_names"))
    yolo_detector = YOLODetector(config["yolo_model_path"], class_mapper, conf_threshold=0.25)
    mp_detector = MediaPipeDetector(config["mediapipe_model_path"])
    motion_estimator = MotionEstimator()

    timeline_builder = TimelineBuilder(fps=metadata['sample_fps'], window_size_sec=config.get("window_size_sec", 1.0))

    # 4. Processing Loop
    print("Starting streaming processing...")
    for frame_idx, frame in tqdm(video_reader.stream(), total=metadata['total_frames'] // video_reader.frame_skip):
        timestamp_ms = int((frame_idx / metadata['fps']) * 1000)

        # Inference
        yolo_res = yolo_detector.detect(frame)
        mp_res = mp_detector.detect(frame, timestamp_ms)

        # Motion
        motion_score = motion_estimator.calculate_motion(mp_res['landmarks'], metadata['width'], metadata['height'])

        # Build Frame Data
        frame_data = {
            "frame_idx": frame_idx,
            "timestamp_ms": timestamp_ms,
            "person_present": mp_res['person_present'],
            "ball_count": yolo_res['ball_count'],
            "racket_count": yolo_res['racket_count'],
            "max_ball_conf": yolo_res['max_ball_conf'],
            "max_racket_conf": yolo_res['max_racket_conf'],
            "motion_score": motion_score
        }

        timeline_builder.add_frame_data(frame_idx, frame_data)

    # Cleanup
    video_reader.release()
    mp_detector.close()

    # 5. Build Timeline
    windows = timeline_builder.finalize()

    # 6. Run Layer 1 & 2
    l1_segmenter = Layer1Segmenter(sustained_absence_sec=config.get("sustained_absence_sec", 3.0), window_size_sec=config.get("window_size_sec", 1.0))
    l1_segments = l1_segmenter.process(windows)

    l2_scorer = Layer2ActivityScorer()
    windows = l2_scorer.process(windows)

    l2_candidates_conservative = l2_scorer.extract_candidates(windows, "conservative")
    l2_candidates_medium = l2_scorer.extract_candidates(windows, "medium")
    l2_candidates_aggressive = l2_scorer.extract_candidates(windows, "aggressive")

    # 7. Export Data
    print(f"Exporting data to {output_dir}...")

    csv_fields = [
        "window_index", "start_time_sec", "end_time_sec", "frame_start", "frame_end",
        "person_present_ratio", "person_detection_count", "ball_detection_count",
        "racket_detection_count", "max_ball_confidence", "max_racket_confidence",
        "pose_motion_score", "activity_score", "safe_ignore_score",
        "layer1_state", "layer2_mode_label", "decision_reason"
    ]

    exporter.export_csv("timeline.csv", windows, csv_fields)
    exporter.export_csv("layer2_scores.csv", windows, csv_fields) # We can reuse timeline for scores since they are combined

    exporter.export_json("layer1_segments.json", l1_segments)

    exporter.export_json("layer2_candidate_segments_conservative.json", l2_candidates_conservative)
    exporter.export_json("layer2_candidate_segments_medium.json", l2_candidates_medium)
    exporter.export_json("layer2_candidate_segments_aggressive.json", l2_candidates_aggressive)

    # Export video metadata

    # Export video metadata
    exporter.export_json("video_metadata.json", metadata)

    # Generate summary_report.md
    summary_path = os.path.join(output_dir, "summary_report.md")
    with open(summary_path, "w") as f:
        f.write("# Layer 1 and Layer 2 Summary Report\n\n")
        f.write(f"**Video Metadata:** {metadata}\n\n")
        f.write(f"**Total Timeline Windows:** {len(windows)}\n")
        f.write(f"**Total Layer 1 Segments:** {len(l1_segments)}\n")
        f.write(f"**Conservative Layer 2 Segments:** {len(l2_candidates_conservative)}\n")
        f.write(f"**Medium Layer 2 Segments:** {len(l2_candidates_medium)}\n")
        f.write(f"**Aggressive Layer 2 Segments:** {len(l2_candidates_aggressive)}\n\n")
        f.write("Processing completed successfully.\n")



    visualizer.plot_scores(windows, "activity_score_plot.png")

    print("Done!")

if __name__ == "__main__":
    main()
