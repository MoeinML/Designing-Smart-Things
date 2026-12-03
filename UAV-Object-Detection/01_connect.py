from pysimverse import Drone  # Import the simulator control class.

drone = Drone()  # Create a controller object.
drone.connect()  # Connect to the desktop simulator.
print("Python connected to PySimverse")  # Confirm the script reached this point.
