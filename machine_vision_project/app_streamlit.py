import sys
import os
import json
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# Fix module path
# ---------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR / "machine_vision_project"
sys.path.append(str(PROJECT_DIR))

# ---------------------------------------------------------
# Imports from your project
# ---------------------------------------------------------
from machine_vision_project.perception.detect_color import detect_objects
from machine_vision_project.robot.robot_control import (
    robot_connect,
    robot_disconnect,
    pick_one
)

# ---------------------------------------------------------
# Session State
# ---------------------------------------------------------
def init_state():
    if "detections" not in st.session_state:
        st.session_state.detections = []
    if "robot_connected" not in st.session_state:
        st.session_state.robot_connected = False


# ---------------------------------------------------------
# Load calibration
# ---------------------------------------------------------
def load_calibration():
    calib_path = PROJECT_DIR / "calibration" / "calibration.json"
    if not calib_path.exists():
        return None
    with open(calib_path, "r") as f:
        data = json.load(f)
    return np.array(data["H"], dtype=np.float64)


# ---------------------------------------------------------
# Draw ONLY filtered objects
# ---------------------------------------------------------
def annotate_image(image, rows):

    annotated = image.copy()

    for row in rows:

        u = int(row["pixel_u"])
        v = int(row["pixel_v"])

        # Draw center point
        cv2.circle(annotated, (u, v), 6, (0, 0, 255), -1)

        # Draw highlight box
        cv2.rectangle(
            annotated,
            (u - 25, v - 25),
            (u + 25, v + 25),
            (0, 255, 0),
            2
        )

        label = f"{row['color']} {row['shape']}"
        if row["robot_x"] is not None:
            label += f" ({row['robot_x']:.1f},{row['robot_y']:.1f})"

        cv2.putText(
            annotated,
            label,
            (u + 10, v - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 0, 0),
            2
        )

    return annotated


# ---------------------------------------------------------
# Main App
# ---------------------------------------------------------
def main():

    st.set_page_config(layout="wide")
    init_state()

    st.title("Dobot MG400 Vision Pick-and-Place")

    # ================= SIDEBAR =================
    with st.sidebar:

        st.subheader("Detection Settings")

        selected_color = st.selectbox(
            "Color",
            ["any", "red", "green", "blue", "yellow"]
        )

        selected_shape = st.selectbox(
            "Shape",
            ["any", "circle", "square", "rectangle", "triangle"]
        )

        st.subheader("Robot Settings")

        robot_ip = st.text_input("Robot IP", value="192.168.1.6")

        col1, col2 = st.columns(2)

        if col1.button("Connect"):
            try:
                robot_connect()
                st.session_state.robot_connected = True
                st.success("Robot connected")
            except Exception as e:
                st.error(e)

        if col2.button("Disconnect"):
            robot_disconnect()
            st.session_state.robot_connected = False
            st.success("Robot disconnected")

    # ================= DETECTION =================

    if st.button("Detect Objects", type="primary"):

        results = detect_objects(show_windows=False)
        H = load_calibration()

        rows = []

        for idx, obj in enumerate(results, start=1):

            u, v = obj["pixel"]
            rx, ry = obj["robot"]

            color = obj.get("color", "unknown")
            shape = obj.get("shape", "unknown")

            # Filter by color
            if selected_color != "any" and color != selected_color:
                continue

            # Filter by shape
            if selected_shape != "any" and shape != selected_shape:
                continue

            rows.append({
                "id": idx,
                "pixel_u": u,
                "pixel_v": v,
                "color": color,
                "shape": shape,
                "robot_x": rx,
                "robot_y": ry
            })

        st.session_state.detections = rows

    detections = st.session_state.detections

    # ================= LAYOUT =================
    left, right = st.columns([3, 2])

    with left:

        image_path = PROJECT_DIR / "output" / "annotated_result.jpg"

        if image_path.exists():

            image = cv2.imread(str(image_path))

            # IMPORTANT: redraw only filtered objects
            annotated = annotate_image(image, detections)

            annotated = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            st.image(annotated, use_container_width=True)

        else:
            st.warning("No detection image available")

    with right:

        st.subheader("Detected Objects")

        if not detections:
            st.write("Run detection first.")
            return

        df = pd.DataFrame(detections)
        st.dataframe(df, use_container_width=True)

        selectable = [
            row["id"] for row in detections
            if row["robot_x"] is not None
        ]

        if not selectable:
            st.warning("No calibrated robot coordinates available.")
            return

        selected_id = st.selectbox("Select Object", selectable)

        if st.button("Pick Selected"):

            if not st.session_state.robot_connected:
                st.error("Connect robot first")
            else:
                row = next(r for r in detections if r["id"] == selected_id)
                pick_one((row["robot_x"], row["robot_y"]))
                st.success(f"Picked object #{selected_id}")

        if st.button("Pick All"):

            if not st.session_state.robot_connected:
                st.error("Connect robot first")
            else:
                for row in detections:
                    pick_one((row["robot_x"], row["robot_y"]))
                st.success("Finished picking all objects")


if __name__ == "__main__":
    main()