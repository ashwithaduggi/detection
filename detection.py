import cv2
import csv
from datetime import datetime
from ultralytics import YOLO
# --- ADDITION 1: Import your separate uploader ---
import drive_upload

# 1. Load the Model
model = YOLO('yolov8n.pt')

# 2. Setup CSV File
csv_filename = "unique_detections.csv"
csv_file = open(csv_filename, mode='w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Timestamp', 'Track_ID', 'Object_Name', 'Confidence'])

# 3. Memory for Unique Objects
recorded_ids = set()

# 4. Open Camera
cap = cv2.VideoCapture(0)
print(f"Tracking started. Press 'q' to stop and upload to Drive.")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    results = model.track(frame, persist=True, tracker="botsort.yaml", verbose=False)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if results[0].boxes.id is not None:
        track_ids = results[0].boxes.id.int().cpu().tolist()
        class_ids = results[0].boxes.cls.int().cpu().tolist()
        confidences = results[0].boxes.conf.cpu().tolist()

        for track_id, class_id, conf in zip(track_ids, class_ids, confidences):
            if track_id not in recorded_ids:
                recorded_ids.add(track_id)
                object_name = model.names[class_id]
                csv_writer.writerow([current_time, track_id, object_name, round(conf, 2)])
                # Flush ensures data is written to disk immediately
                csv_file.flush()

    annotated_frame = results[0].plot()
    cv2.putText(annotated_frame, f"Unique Objects: {len(recorded_ids)}",
                (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    cv2.imshow("Unique Object Counter", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 5. Cleanup
cap.release()
csv_file.close() # Close the file so it's ready for upload
cv2.destroyAllWindows()

# --- ADDITION 2: Call the upload function ---
print("Session finished. Initiating Drive upload...")
drive_upload.upload_to_drive(csv_filename)


"""import cv2
import csv
from datetime import datetime
from ultralytics import YOLO

# 1. Load the Model (nano version for best performance on laptops)
model = YOLO('yolov8n.pt')

# 2. Setup CSV File
# 'w' creates a fresh file every time you run the script
csv_filename = "unique_detections.csv"
csv_file = open(csv_filename, mode='w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Timestamp', 'Track_ID', 'Object_Name', 'Confidence'])

# 3. Memory for Unique Objects
# This set keeps track of IDs so we don't save the same person twice
recorded_ids = set()

# 4. Open Camera
cap = cv2.VideoCapture(0)

print(f"Tracking started. Saving unique objects to {csv_filename}...")
print("Press 'q' to stop.")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    # Run Tracking (persist=True is key for unique IDs)
    results = model.track(frame, persist=True, tracker="botsort.yaml", verbose=False)

    # Get current time for the CSV log
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Check if any objects were detected/tracked
    if results[0].boxes.id is not None:
        # Extract tracking data
        track_ids = results[0].boxes.id.int().cpu().tolist()
        class_ids = results[0].boxes.cls.int().cpu().tolist()
        confidences = results[0].boxes.conf.cpu().tolist()

        for track_id, class_id, conf in zip(track_ids, class_ids, confidences):
            # LOGIC: Only save if this is a NEW ID we haven't seen before
            if track_id not in recorded_ids:
                recorded_ids.add(track_id)
                object_name = model.names[class_id]

                # Write unique detection to CSV
                csv_writer.writerow([current_time, track_id, object_name, round(conf, 2)])
                print(f"New Log: {object_name} (ID: {track_id})")

    # 5. Visualization
    annotated_frame = results[0].plot()

    # Display the unique count on the camera feed
    cv2.putText(
        annotated_frame,
                                          f"Unique Objects: {len(recorded_ids)}",
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3
    )

    cv2.imshow("Unique Object Counter & CSV Logger", annotated_frame)

    # Quit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 6. Cleanup
cap.release()
csv_file.close()
cv2.destroyAllWindows()
print(f"Session finished. Total unique objects recorded: {len(recorded_ids)}")"""




"""import cv2
import csv
from datetime import datetime
from ultralytics import YOLO

# 1. Load the model
model = YOLO('yolov8n.pt')

# 2. Prepare the CSV file
# 'w' mode creates a new file; use 'a' if you want to append to an existing one
csv_file = open('detections.csv', mode='w', newline='')
csv_writer = csv.writer(csv_file)
# Write the header row
csv_writer.writerow(['Timestamp', 'Object_Name', 'Confidence', 'Total_Frame_Count'])

# 3. Initialize Camera
cap = cv2.VideoCapture(0)

print("Recording detections... Press 'q' to stop.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame, stream=True)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for r in results:
        detection_count = len(r.boxes)
        annotated_frame = r.plot()

        # Loop through each detected box to save individual details
        for box in r.boxes:
            # Get class name (e.g., "person", "cell phone")
            cls = int(box.cls[0])
            name = model.names[cls]

            # Get confidence score (0.0 to 1.0)
            conf = round(float(box.conf[0]), 2)

            # Write data row to CSV
            csv_writer.writerow([current_time, name, conf, detection_count])

        # Visual feedback on camera feed
        cv2.putText(annotated_frame, f"Count: {detection_count}", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Object Detection & CSV Logger", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 4. Cleanup
cap.release()
csv_file.close()  # Ensure the file is saved properly
cv2.destroyAllWindows()
print("Detections saved to detections.csv")"""