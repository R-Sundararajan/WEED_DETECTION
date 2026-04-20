from ultralytics import YOLO
model = YOLO(r"New_Folder\Code\runs\detect\train10\weights\best.pt")
model.predict(source=r"New_Folder\dataset\valid\images", save=True)
