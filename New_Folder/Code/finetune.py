from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO(r"New_Folder/Code/runs/detect/train10/weights/best.pt")

    model.train(
        data = r"New_Folder/dataset/data.yaml",
        epochs = 50,
        batch = 16,
        imgsz = 640,
        augment = True
    )
