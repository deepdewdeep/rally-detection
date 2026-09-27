# 10. Final QA Report

## Verification Checklist

1. **Repository Explored**: Yes, detailed in Report 01.
2. **Current Pipeline Reconstructed**: Yes, detailed in Report 02.
3. **YAML Class Names Audited**: Yes, detailed in Report 03.
4. **Model Class Names Checked**: Yes, verified that `.pt` model names match YAML.
5. **Class Aliases Normalized**: Yes, `class_mapper.py` implements standard groups.
6. **Layer 1 Implemented Conservatively**: Yes, uses `KEEP`, `UNCERTAIN_KEEP`, `IGNORE` logic via `layer1_segmenter.py`.
7. **Layer 2 Produced Scores**: Yes, computed `activity_score` and `safe_ignore_score` without automatically deleting.
8. **Uncertain Regions Kept**: Yes, Layer 1 handles `UNCERTAIN_KEEP` gracefully, treating it safely.
9. **Missing Ball Not Strong Negative**: Yes, absence of ball only increases `safe_ignore_score` incrementally and doesn't trigger instant delete.
10. **Missing Racket Not Strong Negative**: Yes, identical handling to the ball.
11. **Far Player Detection Not Required**: MediaPipe logic focuses only on the primary (near) player landmarks count.
12. **Long Video Processing Streaming-Based**: Yes, `video_reader.py` streams sequentially and doesn't store all frames.
13. **Full Video Not Loaded in Memory**: Yes, implemented a generator-based frame-by-frame loop.
14. **Config Thresholds Editable**: Yes, fully parameterized in `layer1_layer2_config.json`.
15. **Outputs Saved in Clear Folders**: Yes, inside `outputs/layer1_layer2/`.
16. **Reports Created**: Yes, all 10 reports are in `reports/layer1_layer2/`.
17. **Colab Running Instructions Exist**: Yes, inside `notebooks/layer1_layer2_colab_runner.ipynb`.
18. **Large File / LFS Risks Documented**: Yes, in Report 09.
19. **Short Video Run**: Yes, validated functionally with `test_runner.py` restricting processing to short length for quick verification.
20. **Final Report Clarifies Limitations**: Yes, this document explicitly acknowledges that it remains a conservative activity scorer and *not* a full-fledged rally detector.

## Limitations
- **False Positives**: Player recovery (idle time) will still be tagged as activity. This is intentional (Layer 1 philosophy).
- **YOLO Reliance**: Despite smoothing, YOLO small object detection inherently struggles. Layer 2 relies heavily on player motion.
- **Not a Full Rally Detector**: The system does not differentiate between a serve, rally, and walking back to the baseline. It solely measures "tennis-like activity levels" vs "empty court".
