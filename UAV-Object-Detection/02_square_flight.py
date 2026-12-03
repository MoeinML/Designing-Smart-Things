from pysimverse import Drone  # Interface to the simulated drone.
import time  # Used for short pauses between commands.

drone = Drone()  # Create the controller.
drone.connect()  # Connect to PySimverse Free Play.
airborne = False  # Track whether takeoff was requested.


def return_to_start_heading(rotated_deg):
    """Rotate back toward the starting heading if angle tracking is non-zero."""
    if rotated_deg % 360 != 0:
        back_angle = -(rotated_deg % 360)
        if back_angle < -180:
            back_angle += 360
        elif back_angle > 180:
            back_angle -= 360
        print(f"Returning to start heading ({back_angle} deg)...")
        drone.rotate(back_angle)
        time.sleep(max(2.0, abs(back_angle) / 90.0 * 2.5))


try:
    drone.take_off(takeoff_height=100)  # Take off to the chosen height.
    airborne = True
    time.sleep(2.0)  # Allow the drone to stabilize at the starting point.

    # Ensure mission starts cleanly from the initial reference orientation
    return_to_start_heading(0)
    print("Starting square mission from initial reference point/heading.")

    total_rotated_deg = 0

    for side in range(4):  # Repeat once for each square side.
        print(f"Flying side {side + 1}/4")
        drone.move_forward(100)  # Move relative to the drone's heading.
        time.sleep(1.2)
        drone.rotate(90)  # Turn 90 degrees for the next side.
        total_rotated_deg += 90
        time.sleep(1.5)

    # Confirm return to starting heading after 4 x 90 = 360 degrees
    return_to_start_heading(total_rotated_deg)
    print(f"Returned to initial heading (total rotated: {total_rotated_deg} deg).")

finally:
    if airborne:
        drone.land()  # Attempt a safe end to the mission.

print("Square mission complete")
