# machine-vision-project00
# Machine Vision Based Pick-and-Place System using Dobot MG400
# team members: Fardin Hossain Ifty, Mayeesha Fairuz Ariba, Tanvir Ahmed
# https://github.com/fardinifty/machine-vision-project00

## 1. Introduction

In this project a machine vision based pick-and-place system was developed using the Dobot MG400 robot, a camera, and Python programming. The aim of the project was to create a system capable of detecting objects located in the robot workspace and automatically commanding the robot to pick them.

The camera is positioned above the working area to capture images of the workspace. These images are processed using computer vision techniques to detect objects based on their color and shape. After detecting the objects, the system calculates their positions and converts them from image pixel coordinates into robot coordinates.

To achieve this conversion, a calibration process is performed to obtain a transformation matrix between the camera image and the robot workspace. The calculated robot coordinates are then used to control the robot arm so that it can move to the correct position and pick the object.

In addition, a graphical interface was developed using Streamlit. This interface allows the user to detect objects, filter them based on their properties, and command the robot to perform pick-and-place operations.

The completed system demonstrates how machine vision techniques can be combined with robotic systems to automate object handling tasks.

---

## 2. System Implementation

The overall system consists of several important components: camera calibration, object detection, coordinate transformation, robot control, and the user interface.

### 2.1 Camera Calibration

Camera calibration is necessary to determine the relationship between the camera image and the robot coordinate system. In this project, a planar homography transformation was used for this purpose.

During calibration, several points in the workspace were selected in the camera image and their corresponding robot coordinates were recorded. Using these corresponding points, a homography matrix was calculated and saved in a calibration file.

This matrix is later used to transform pixel coordinates from the image into robot coordinates. Accurate calibration is essential because even small calibration errors can lead to incorrect robot positioning.
![alt text](image.png)

---

### 2.2 Object Detection

Object detection was implemented using OpenCV. The camera captures an image of the workspace, and the image is converted from the BGR color space to the HSV color space. HSV is commonly used in color detection because it separates color information from brightness.

Different HSV ranges were defined for detecting colors such as red, green, blue, and yellow. Binary masks were created to isolate pixels that fall within these color ranges.

To improve detection quality, morphological operations were applied to remove noise and small unwanted regions from the mask image.

Contours were then extracted from the mask. Each contour represents a detected object in the workspace. Small contours were ignored to avoid false detections.

The center position of each object was calculated using image moments.

![alt text](image-1.png)

---

### 2.3 Shape Recognition

After detecting the object contours, shape classification was performed using contour approximation. The Douglas–Peucker algorithm was used to approximate the contour shape.

The number of vertices in the approximated contour provides information about the object shape. For example:

Three vertices correspond to a triangle

Four vertices correspond to a square or rectangle

More vertices indicate a circular shape

This method allows the system to classify different geometric shapes detected in the workspace.

The detected color, shape, and pixel location of each object are stored for further processing.

---

### 2.4 Pixel to Robot Coordinate Transformation

Once the object location is detected in the image, its position must be translated into the robot coordinate system.

This conversion is performed using the homography matrix obtained during calibration. The pixel coordinates are represented in homogeneous form and multiplied by the homography matrix to compute the corresponding robot coordinates.

Through this transformation, the system can accurately determine where the robot should move in order to reach the detected object.


---

### 2.5 Robot Control

Robot control was implemented using Python functions that communicate with the Dobot MG400 controller.

The system connects to the robot using its IP address. Once connected, movement commands can be sent to the robot to perform the required operations.

The pick-and-place sequence follows these steps:

The robot moves to a safe position above the object.

The robot lowers the end effector to the object position.

The suction gripper is activated to pick the object.

The robot lifts the object from the workspace.

The robot moves to the predefined drop location.

The object is released.

This sequence allows the robot to handle multiple objects automatically.

---

### 2.6 Streamlit Interface

To make the system easier to operate, a graphical user interface was developed using Streamlit.

Through this interface, the user can:

Detect objects in the workspace

Filter objects by color or shape

Connect or disconnect the robot

Select a specific object to pick

Execute pick-and-place actions

The interface also displays the camera image with annotations showing detected objects and their calculated coordinates.

![alt text](image-2.png)

---

## 3. System Operation

During system operation, the camera captures an image of the workspace containing multiple objects. The detection algorithm processes the image and identifies the objects along with their positions.

The pixel coordinates of the objects are then transformed into robot coordinates using the calibration matrix. These coordinates are displayed on the annotated image as well as in the interface table.

The user can choose to pick a single object or command the robot to pick all detected objects. The robot then moves to each location and performs the pick-and-place operation automatically.

The detection process is very fast and typically completes within a fraction of a second. The robot requires only a few seconds to complete each pick-and-place cycle.

---

## 4. Discussion

Throughout the development of this project, several challenges were encountered during implementation and testing.

One of the main difficulties was the calibration stage. Accurate calibration was required in order to correctly transform pixel coordinates into robot coordinates. Small errors in selecting calibration points resulted in noticeable inaccuracies in robot positioning. Because of this, the calibration procedure had to be repeated several times until the robot could reliably reach the object centers.

Another challenge involved adjusting the color detection parameters. The HSV thresholds needed to be carefully tuned according to the lighting conditions of the workspace. Changes in lighting sometimes caused the system to misidentify object colors or label them as unknown.

Shape detection also required experimentation. Although contour approximation is effective for recognizing simple shapes, irregular edges or small distortions sometimes affected the classification results. Adjusting contour filtering thresholds improved the reliability of the detection process.

The entire project took approximately one week to complete. During this time we worked together to implement the different components and test the system repeatedly. A large portion of the time was spent debugging the coordinate mapping and detection pipeline.

Once the system was properly calibrated and tuned, it performed efficiently. Object detection runs very quickly, and the robot is able to execute the pick-and-place sequence within a few seconds for each object. Overall, the project demonstrates the practical integration of computer vision and robotics for automated object manipulation.