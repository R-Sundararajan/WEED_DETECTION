from ultralytics import YOLO
if __name__ == "__main__":
    model = YOLO("yolov8n.pt")

    model.train(
        data=r"New_Folder\dataset\data.yaml",
        epochs=100,
        batch= 8,
        imgsz=640,
        device=0,
        amp=True
    )
