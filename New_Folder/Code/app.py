import streamlit as st
from ultralytics import YOLO
import os
import zipfile
import tempfile
import glob
import cv2
import threading
import time
import torch

# Threaded video stream class for drone or webcam footage
class ThreadedStream:
    """Threaded capture for RTSP/UDP/network streams. Keeps latest frame in `self.frame`."""
    def __init__(self, src, queue_size=1, backend=cv2.CAP_ANY):
        # Convert "0" string to int 0 automatically
        if isinstance(src, str) and src.strip().isdigit():
            src = int(src)

        # Try MSMF first (works best on Windows webcams), then fallback to CAP_ANY
        self.cap = cv2.VideoCapture(src, cv2.CAP_MSMF)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(src, cv2.CAP_ANY)

        # Final check
        if not self.cap.isOpened():
            print("DEBUG: failed to open", src, type(src))
            raise ValueError(f"Failed to open video source: {src}")

        # Optional: show which backend was chosen
        backend_name = self.cap.getBackendName()
        print(f"[INFO] OpenCV backend in use: {backend_name}")

        self.stopped = False
        self.frame = None
        self.lock = threading.Lock()
        self.thread = threading.Thread(target=self.update, daemon=True)
        self.thread.start()

    def update(self):
        while not self.stopped:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue
            with self.lock:
                self.frame = frame

    def read(self):
        with self.lock:
            return None if self.frame is None else self.frame.copy()

    def release(self):
        self.stopped = True
        if self.thread.is_alive():
            self.thread.join(timeout=1.0)
        self.cap.release()


# Load YOLO model
model_path = r"New_Folder\Code\runs\detect\train14\weights\best.pt"
model = YOLO(model_path)
# Attempt to use GPU if available
if torch.cuda.is_available():
    model.to('cuda')



st.title("🌱 Weed Detection in Plants")
st.write("Choose whether to upload a **single image** or a **ZIP folder of images**.")

# Radio button for mode selection
mode = st.radio("Select Upload Mode:", ("Single Image", "ZIP Folder", "Video File", "Drone Stream (RTSP)"))


# ---------------- SINGLE IMAGE MODE ----------------
if mode == "Single Image":
    uploaded_file = st.file_uploader("Upload a single image...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        temp_path = "temp_image.jpg"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.image(temp_path, caption="Uploaded Image", width="stretch")

        with st.spinner("🔍 Detecting weeds..."):
            results = model.predict(
                temp_path,
                save=True,
                project="results",
                name="single_preds",
                exist_ok=True
            )

        st.success("✅ Detection complete!")

        result_img_path = os.path.join("results", "single_preds", os.path.basename(temp_path))
        if os.path.exists(result_img_path):
            st.image(result_img_path, caption="Detection Result", width="stretch")

# ---------------- ZIP FOLDER MODE ----------------
elif mode == "ZIP Folder":
    uploaded_zip = st.file_uploader("Upload a ZIP file containing images...", type=["zip"])

    if uploaded_zip is not None:
        with tempfile.TemporaryDirectory() as temp_dir:
            zip_path = os.path.join(temp_dir, "images.zip")

            with open(zip_path, "wb") as f:
                f.write(uploaded_zip.getbuffer())

            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(temp_dir)

            st.info("✅ ZIP extracted successfully!")

            image_files = glob.glob(os.path.join(temp_dir, "**", "*.jpg"), recursive=True) + \
                          glob.glob(os.path.join(temp_dir, "**", "*.jpeg"), recursive=True) + \
                          glob.glob(os.path.join(temp_dir, "**", "*.png"), recursive=True)

            if not image_files:
                st.error("⚠️ No images found inside ZIP!")
            else:
                st.write(f"Found **{len(image_files)} images**. Running detection...")

                with st.spinner("🔍 Detecting weeds in images..."):
                    results = model.predict(
                        image_files,
                        save=True,
                        project="results",
                        name="batch_preds",
                        exist_ok=True
                    )

                st.success("✅ Batch detection complete!")

                result_dir = os.path.join("results", "batch_preds")
                for img_file in image_files:
                    result_img_path = os.path.join(result_dir, os.path.basename(img_file))
                    if os.path.exists(result_img_path):
                        st.image(result_img_path, caption=f"Result: {os.path.basename(img_file)}", width="stretch")
# ---------------- DRONE STREAM MODE ----------------
elif mode == "Drone Stream (RTSP)":
    # Input field
    video_source_input = st.text_input("Enter drone camera stream URL (RTSP/UDP) or '0' for webcam:", "0")

    # Convert "0" string to integer 0 for local webcam
    if video_source_input.strip() == "0":
        video_source = 0
    else:
        video_source = video_source_input

    # --- Control UI ---
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        start_btn = st.button("Start Drone Stream")
    with col2:
        stop_btn = st.button("Stop Drone Stream")
    with col3:
        frame_skip = st.slider("Process every Nth frame (higher -> faster)", 1, 6, 2)
        imgsz = st.selectbox("Inference image size (smaller -> faster)", [128, 256, 384, 640], index=2)
        conf_thres = st.slider("Confidence threshold", 10, 80, 40) / 100.0

    # Placeholders for live output
    live_placeholder = st.empty()
    fps_text = st.empty()
    status = st.empty()

    # Device setup
    device = "cuda" if torch.cuda.is_available() else "cpu"
    half = True if device == "cuda" else False

    # --- Initialize session state variables ---
    if "drone_running" not in st.session_state:
        st.session_state.drone_running = False
    if "stream" not in st.session_state:
        st.session_state.stream = None

    # --- Handle start button ---
    if start_btn and st.session_state.stream is None:
        try:
            status.info(f"Connecting to video source: {video_source}")
            st.session_state.stream = ThreadedStream(video_source)
            st.session_state.drone_running = True
            st.success("✅ Video source connected successfully!")
        except Exception as e:
            st.error(f"Failed to open video source: {e}")
            st.session_state.stream = None
            st.session_state.drone_running = False

    # --- Handle stop button ---
    if stop_btn and st.session_state.stream is not None:
        st.session_state.stream.release()
        st.session_state.stream = None
        st.session_state.drone_running = False
        st.success("🛑 Stream stopped.")

    # --- If stream is running, process frames ---
    if st.session_state.drone_running and st.session_state.stream is not None:
        stream = st.session_state.stream
        frame_idx = 0
        last_time = time.time()

        try:
            while st.session_state.drone_running:
                frame = stream.read()
                if frame is None:
                    time.sleep(0.01)
                    continue

                # Run YOLO inference on selected frames
                if frame_idx % frame_skip == 0:
                    results = model.predict(
                        frame,
                        imgsz=imgsz,
                        conf=conf_thres,
                        device=device,
                        half=half
                    )
                    annotated = results[0].plot()
                else:
                    annotated = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                live_placeholder.image(annotated, width="stretch")

                # FPS tracking
                now = time.time()
                fps = 1.0 / max(now - last_time, 1e-6)
                fps_text.text(f"FPS: {fps:.1f} | Device: {device}")
                last_time = now
                frame_idx += 1
                time.sleep(0.001)

        except Exception as e:
            st.error(f"Stream error: {e}")
            st.session_state.drone_running = False
            if st.session_state.stream:
                st.session_state.stream.release()
                st.session_state.stream = None

# ---------------- VIDEO FILE MODE ----------------
elif mode == "Video File":
    uploaded_video = st.file_uploader("Upload a video file...", type=["mp4", "avi", "mov", "mkv"])

    if uploaded_video is not None:
        temp_video_path = "temp_video.mp4"
        with open(temp_video_path, "wb") as f:
            f.write(uploaded_video.getbuffer())

        st.video(temp_video_path, format="video/mp4")

        with st.spinner("🔍 Detecting weeds in video..."):
            results = model.predict(
                temp_video_path,
                save=True,
                project="results",
                name="video_preds",
                exist_ok=True
            )

        st.success("✅ Video detection complete!")

        result_video_path = os.path.join("results", "video_preds", os.path.basename(temp_video_path))
        if os.path.exists(result_video_path):
            st.video(result_video_path, format="video/mp4")

