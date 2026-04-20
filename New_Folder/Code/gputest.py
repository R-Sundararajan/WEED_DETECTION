from ultralytics import YOLO
import torch

print("CUDA available:", torch.cuda.is_available(), "\nCUDA version:", torch.version.cuda)
model = YOLO("yolov8n.pt").to("cuda")
print("Model device:", model.device)
