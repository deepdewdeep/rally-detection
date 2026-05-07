# 09. Colab Runtime and Video Processing Notes

## Large File and Memory Strategy
- **Streaming over Batching**: The previous approach loaded frames and appended them to video writers. This approach processes frames in a generator loop and saves metadata to memory, which is significantly smaller than frames.
- **Configurable Subsampling**: If 30 FPS is too slow, users can set `sample_fps` to 10 or 15 in the configuration to skip frames, trading precision for speed.

## Git LFS Limitations
- Git LFS tracks `.mp4`, `.mov`, and `.pt` files.
- Users uploading their own long videos to Colab should bypass GitHub entirely (e.g., loading directly from Google Drive) to avoid massive LFS bandwidth quotas.

## Execution Requirements
- Ensure `pip install mediapipe ultralytics opencv-python matplotlib` is executed.
- The notebook `notebooks/layer1_layer2_colab_runner.ipynb` is pre-configured to download the necessary MediaPipe model weights automatically.
