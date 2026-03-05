import cv2
import numpy as np
import json
import os


"""
Calibration Module

This module performs planar homography calibration between
camera pixel coordinates and robot Cartesian coordinates.

Four image points are selected manually and their corresponding
robot coordinates are provided. A homography matrix is computed
and saved together with the calibration corner data.
"""


# Global storage
image_points = []
robot_points = []


def mouse_callback(event, x, y, flags, param):
    """
    Stores pixel coordinate when left mouse button is clicked.
    """

    global image_points

    if event == cv2.EVENT_LBUTTONDOWN:
        print("Selected image pixel coordinate:", x, y)
        image_points.append([x, y])


def run_calibration():
    """
    Executes full calibration procedure and stores:
    - Homography matrix
    - Image corner points
    - Robot corner points
    """

    global image_points, robot_points

    # Reset lists to avoid accumulation if run multiple times
    image_points = []
    robot_points = []

    print("Starting camera to robot planar calibration")

    # Absolute path to project calibration folder
    base_dir = os.path.dirname(os.path.dirname(__file__))
    calib_dir = os.path.join(base_dir, "calibration")
    os.makedirs(calib_dir, exist_ok=True)

    calib_path = os.path.join(calib_dir, "calibration.json")

    # Initialize camera
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
    print("Camera opened:", cap.isOpened())

    if not cap.isOpened():
        print("Camera initialization failed")
        return

    cv2.namedWindow("Calibration")
    cv2.setMouseCallback("Calibration", mouse_callback)

    print("Click four points in order:")
    print("1 Top left")
    print("2 Top right")
    print("3 Bottom right")
    print("4 Bottom left")
    print("Press q after selecting points")

    # Display loop
    while True:
        ret, frame = cap.read()

        if not ret:
            print("Frame capture failed")
            break

        for p in image_points:
            cv2.circle(frame, tuple(p), 6, (0, 0, 255), -1)

        cv2.imshow("Calibration", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    # Validate number of points
    if len(image_points) != 4:
        print("Exactly four non collinear points are required")
        return

    print("Enter corresponding robot coordinates")

    # Collect robot coordinates
    for i, p in enumerate(image_points):
        print("Image point", i + 1, "pixel:", p)

        rx = float(input("Enter Robot X: "))
        ry = float(input("Enter Robot Y: "))

        robot_points.append([rx, ry])

    # Convert to NumPy arrays
    img = np.array(image_points, dtype=np.float64)
    rob = np.array(robot_points, dtype=np.float64)

    # Compute homography
    H, _ = cv2.findHomography(img, rob)

    print("Homography matrix computed successfully")
    print(H)

    # Store calibration data
    calibration_data = {
        "H": H.tolist(),
        "image_points": image_points,
        "robot_points": robot_points
    }

    with open(calib_path, "w") as f:
        json.dump(calibration_data, f, indent=4)

    print("Calibration saved to:")
    print(calib_path)

    print("Stored image points:")
    for p in image_points:
        print(p)

    print("Stored robot points:")
    for p in robot_points:
        print(p)

    print("Stored homography matrix:")
    print(H)


if __name__ == "__main__":
    run_calibration()