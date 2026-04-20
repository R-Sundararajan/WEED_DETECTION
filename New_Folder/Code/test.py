from ultralytics import YOLO
if __name__ == "__main__":
    model = YOLO(r"New_Folder\Code\runs\detect\train10\weights\best.pt")

    metrics = model.val(data=r"New_Folder\dataset\data.yaml")
    print(metrics)