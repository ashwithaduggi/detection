from flask import Flask, render_template, jsonify
import cv2
import csv
import os
import threading
from datetime import datetime
from ultralytics import YOLO
import drive_upload

app = Flask(__name__)

# Global variable to control the detection loop
detection_active = False


def run_detection_logic():
    global detection_active
    model = YOLO('yolov8n.pt')
    csv_filename = "unique_detections.csv"

    # Initialize CSV
    with open(csv_filename, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'Track_ID', 'Object_Name', 'Confidence'])

    recorded_ids = set()
    cap = cv2.VideoCapture(0)

    while detection_active and cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        results = model.track(frame, persist=True, verbose=False)

        if results[0].boxes.id is not None:
            track_ids = results[0].boxes.id.int().cpu().tolist()
            class_ids = results[0].boxes.cls.int().cpu().tolist()
            confidences = results[0].boxes.conf.cpu().tolist()

            with open(csv_filename, mode='a', newline='') as f:
                writer = csv.writer(f)
                for tid, cid, conf in zip(track_ids, class_ids, confidences):
                    if tid not in recorded_ids:
                        recorded_ids.add(tid)
                        writer.writerow(
                            [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), tid, model.names[cid], round(conf, 2)])

        # Show the preview on the PC screen
        cv2.imshow("Detection Active...", results[0].plot())
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    # After loop breaks, upload
    print("Uploading to Drive...")
    drive_upload.upload_to_drive(csv_filename)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/start_detection', methods=['POST'])
def start_detection():
    global detection_active
    if not detection_active:
        detection_active = True
        # Run detection in a separate thread so the web page stays responsive
        thread = threading.Thread(target=run_detection_logic)
        thread.start()
        return jsonify({"status": "Detection Started"})
    return jsonify({"status": "Already Running"})


@app.route('/stop_detection', methods=['POST'])
def stop_detection():
    global detection_active
    detection_active = False
    return jsonify({"status": "Detection Stopped & Uploading..."})


if __name__ == '__main__':
    # host='0.0.0.0' makes it accessible via your PC's IP address
    app.run(host='0.0.0.0', port=5000, debug=True)


"""import streamlit as st
import cv2
import csv
import os
from datetime import datetime
from ultralytics import YOLO
import drive_upload # Your separate upload script

# --- Page Config ---
st.set_page_config(page_title="AI Object Tracker", page_icon="🔍")
st.title("🔍 Unique Object Detection & Cloud Sync")
st.write("Click the button below to start the camera and begin tracking.")


# --- Logic Function ---
def run_detection():
    model = YOLO('yolov8n.pt')
    csv_filename = "unique_detections.csv"

    # Setup CSV
    with open(csv_filename, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'Track_ID', 'Object_Name', 'Confidence'])

    recorded_ids = set()
    cap = cv2.VideoCapture(0)

    # Placeholder for the video stream in the web app
    frame_window = st.image([])
    stop_button = st.button("Stop & Upload to Drive")

    while cap.isOpened():
        success, frame = cap.read()
        if not success or stop_button:
            break

        # Detection & Tracking
        results = model.track(frame, persist=True, verbose=False)

        if results[0].boxes.id is not None:
            track_ids = results[0].boxes.id.int().cpu().tolist()
            class_ids = results[0].boxes.cls.int().cpu().tolist()
            confidences = results[0].boxes.conf.cpu().tolist()

            with open(csv_filename, mode='a', newline='') as f:
                writer = csv.writer(f)
                for tid, cid, conf in zip(track_ids, class_ids, confidences):
                    if tid not in recorded_ids:
                        recorded_ids.add(tid)
                        writer.writerow([datetime.now(), tid, model.names[cid], round(conf, 2)])

        # Display in Web UI
        annotated_frame = results[0].plot()
        # Convert BGR (OpenCV) to RGB (Streamlit)
        annotated_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        frame_window.image(annotated_frame)

    cap.release()
    cv2.destroyAllWindows()

    # Trigger the separate upload code
    st.info("Detection stopped. Uploading to Google Drive...")
    drive_upload.upload_to_drive(csv_filename)
    st.success("✅ File successfully uploaded to Cloud!")


# --- UI Button ---
if st.button("🚀 Start Detecting"):
    run_detection()"""