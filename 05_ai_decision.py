from pysimverse import Drone
from ultralytics import YOLO
import cv2
import numpy as np
import zmq
import time

model = YOLO("yolo11n.pt")
drone = Drone()
drone.connect()
socket = drone.video_socket
socket.setsockopt(zmq.RCVTIMEO, 4000)

cv2.namedWindow("AI garage scan", cv2.WINDOW_NORMAL)
cv2.resizeWindow("AI garage scan", 1280, 720)
airborne = False
streaming = False


def flush_and_get_frame(settle_sec=0.5, max_drain=500):
    """Wait briefly for motion/stream to settle, drain old frames, and return a fresh frame."""
    time.sleep(settle_sec)
    last_msg = None

    for _ in range(max_drain):
        try:
            last_msg = socket.recv(flags=zmq.NOBLOCK)
        except zmq.Again:
            break

    time.sleep(0.25)
    try:
        last_msg = socket.recv(flags=zmq.NOBLOCK)
    except zmq.Again:
        try:
            last_msg = socket.recv()
        except zmq.Again:
            if last_msg is None:
                return None

    return cv2.imdecode(
        np.frombuffer(last_msg, dtype=np.uint8), cv2.IMREAD_COLOR
    )


def return_to_start_heading(rotated_deg):
    """Rotate back toward the starting heading if angle tracking is non-zero."""
    if rotated_deg % 360 != 0:
        back_angle = -(rotated_deg % 360)
        # Normalize to [-180, 180] for cleaner rotation
        if back_angle < -180:
            back_angle += 360
        elif back_angle > 180:
            back_angle -= 360
        print(f"Returning to start heading ({back_angle} deg)...")
        drone.rotate(back_angle)
        time.sleep(max(2.5, abs(back_angle) / 45.0 * 3.5))


try:
    drone.streamon()
    streaming = True
    time.sleep(2.0)

    drone.take_off(takeoff_height=100)
    airborne = True
    time.sleep(1.5)

    # Ensure scan starts cleanly from the initial reference orientation
    return_to_start_heading(0)

    prev_gray = None
    total_views = 8
    total_rotated_deg = 0
    bottle_found = False

    for step in range(total_views):
        angle = (step * 45) % 360

        if step > 0:
            drone.rotate(45)
            total_rotated_deg += 45
            time.sleep(4.0)

        frame = flush_and_get_frame(settle_sec=0.5)
        if frame is None:
            print(f"View {step + 1}/{total_views} ({angle} deg): no frame")
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if prev_gray is not None:
            diff = float(np.mean(cv2.absdiff(prev_gray, gray)))
            print(f"View {step + 1}/{total_views} ({angle} deg): frame change = {diff:.2f}")
        else:
            print(f"View {step + 1}/{total_views} ({angle} deg): initial frame after takeoff")
        prev_gray = gray

        result = model.predict(
            frame, imgsz=320, conf=0.25,
            device="cpu", verbose=False
        )[0]

        for box in result.boxes:
            label = model.names[int(box.cls[0])]
            score = float(box.conf[0])
            print(f"  {label}: {score:.2f}")

        # --- AI Decision Block ---
        bottle_found = any(
            (model.names[int(box.cls[0])] == "bottle" or model.names[int(box.cls[0])] == "bottles")
            and float(box.conf[0]) >= 0.20
            for box in result.boxes
        )

        annotated = result.plot()
        h, _ = annotated.shape[:2]
        cv2.rectangle(annotated, (10, h - 42), (255, h - 10), (0, 0, 0), -1)
        cv2.putText(
            annotated, f"View {step + 1}/{total_views} ({angle} deg)",
            (18, h - 18), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 255), 2
        )

        if bottle_found:
            print("Bottle detected: inspection target found")
            cv2.imwrite("target_bottle.jpg", annotated)
            cv2.imshow("AI garage scan", annotated)
            cv2.waitKey(1000)
            break

        cv2.imwrite(f"garage_scan_{step + 1}.jpg", annotated)
        cv2.imshow("AI garage scan", annotated)
        if cv2.waitKey(600) & 0xFF == ord("q"):
            break

    # Complete the full 360-degree turn if bottle was not found
    if not bottle_found:
        drone.rotate(45)
        total_rotated_deg += 45
        time.sleep(2.8)
        print("Returned to initial heading (360 / 0 deg).")

finally:
    if airborne:
        drone.land()
    if streaming:
        drone.streamoff()
    cv2.destroyAllWindows()
