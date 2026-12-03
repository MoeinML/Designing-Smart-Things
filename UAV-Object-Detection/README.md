## Scripts Overview (`01` – `05`)

This repository demonstrates a progressive UAV simulation workflow in **PySimverse**, moving from basic connectivity and flight control to real-time AI object detection using **YOLO11n**:

1. **`01_connect_2.py` — Simulator Connection:** Initializes the drone controller and verifies the connection to the PySimverse desktop simulator.
2. **`02_square_flight_2.py` — Autonomous Square Flight:** Takes off to a set altitude, flies a closed square path using four 90-degree turns, returns to the initial heading, and lands safely.
3. **`03_camera_check_2.py` — Live Video Stream Verification:** Connects to the ZeroMQ video socket (`video_socket`), decodes incoming JPEG frames, and displays the real-time camera feed via OpenCV.
4. **`04_ai_scan_2.py` — 360° AI Environment Scan:** Performs a full 360-degree hover scan in 8 steps (45° increments), flushes stale buffered frames, runs `YOLO11n` object detection at each angle, and saves annotated views (`garage_scan_1.jpg`–`8.jpg`).
5. **`05_ai_decision_2.py` — Target-Driven AI Decision Making:** Extends the 360-degree scan with autonomous decision logic—monitoring detections at each angle and immediately halting the search to save `target_bottle.jpg` once a `bottle` is identified (confidence $\ge 0.20$).
