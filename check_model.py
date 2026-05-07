import torch
from ultralytics import YOLO

model = YOLO('best (2).pt')
print("Model names:", model.names)
