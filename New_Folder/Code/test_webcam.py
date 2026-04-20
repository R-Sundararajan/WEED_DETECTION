import cv2

def main():
    print("🔍 Opening webcam... (press 'q' to quit window)")
    
    # Try the default webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Could not open webcam. Try changing the index (1, 2, etc.) or check camera permissions.")
        return

    print("✅ Webcam opened successfully!")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Frame not received. Exiting...")
            break

        # Display the frame in a window
        cv2.imshow("Webcam Test - Press 'q' to quit", frame)

        # Wait 1 ms between frames; exit if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Webcam test ended successfully.")

if __name__ == "__main__":
    main()
