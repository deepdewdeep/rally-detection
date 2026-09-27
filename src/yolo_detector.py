from ultralytics import YOLO
import torch

class YOLODetector:
    def __init__(self, model_path, class_mapper, conf_threshold=0.25):
        self.device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
        self.model = YOLO(model_path).to(self.device)
        self.class_mapper = class_mapper
        self.conf_threshold = conf_threshold

    def detect(self, frame):
        # We use verbose=False to prevent flooding the console in Colab
        results = self.model.predict(frame, conf=self.conf_threshold, verbose=False, device=self.device)

        detections = {"ball_count": 0, "racket_count": 0, "max_ball_conf": 0.0, "max_racket_conf": 0.0}

        if not results or len(results) == 0:
            return detections

        boxes = results[0].boxes
        if boxes is None:
            return detections

        for box in boxes:
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            group = self.class_mapper.get_group(cls_id)

            if group == "BALL_GROUP":
                detections["ball_count"] += 1
                detections["max_ball_conf"] = max(detections["max_ball_conf"], conf)
            elif group == "RACKET_GROUP":
                detections["racket_count"] += 1
                detections["max_racket_conf"] = max(detections["max_racket_conf"], conf)

        return detections
