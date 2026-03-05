import argparse
import sys
import os

from perception.detect_color import detect_objects
from robot.robot_control import (
    robot_connect,
    robot_disconnect,
    pick_one
)



# Print detection results clearly
def print_results(results):

    print("\n==============================")
    print(f"Total objects detected: {len(results)}")
    print("==============================\n")

    for i, obj in enumerate(results):

        px, py = obj["pixel"]
        rx, ry = obj["robot"]
        color = obj.get("color", "unknown")

        print(f"Target {i+1}")
        print(f"  Pixel (u,v): ({px:.1f}, {py:.1f})")
        print(f"  Robot (X,Y): ({rx:.2f}, {ry:.2f})")
        print(f"  Color      : {color}")
        print()


# Filter objects by color
def filter_by_color(results, selected_color):

    if selected_color == "any":
        return results

    filtered = []

    for obj in results:
        if obj.get("color") == selected_color:
            filtered.append(obj)

    return filtered


# PLAN MODE
def run_plan_mode(results):

    print("\nPLAN MODE: Robot will NOT move")

    if len(results) == 0:
        print("No objects found")
        return

    print_results(results)


# EXECUTE MODE
def run_execute_mode(results):

    if len(results) == 0:
        print("No objects found. Robot will not move.")
        return

    print("\nEXECUTE MODE: Robot will pick objects")

    try:

        robot_connect()

        for i, obj in enumerate(results):

            rx, ry = obj["robot"]
            color = obj.get("color", "unknown")

            print(f"\nPicking object {i+1}")
            print(f"Color: {color}")
            print(f"Robot position: ({rx:.2f}, {ry:.2f})")

            pick_one((rx, ry))

        print("\nAll objects processed successfully")

    except Exception as e:

        print("\nERROR during robot execution:")
        print(e)

    finally:

        robot_disconnect()


# MAIN DETECT FUNCTION

def run_detect(mode, color):

    print("\nStarting detection...")

    results = detect_objects(show_windows=False)

    if results is None:
        print("Detection failed")
        return

    # color
    filtered_results = filter_by_color(results, color)

    print(f"\nObjects after color filter ({color}): {len(filtered_results)}")

    print_results(filtered_results)

    # selected mode
    if mode == "plan":
        run_plan_mode(filtered_results)

    elif mode == "execute":
        run_execute_mode(filtered_results)


#CALIBRATION FILE
def check_calibration():

    calib_path = os.path.join(
        os.path.dirname(__file__),
        "calibration",
        "calibration.json"
    )

    if not os.path.exists(calib_path):

        print("\nERROR: calibration.json not found")
        print("Run calibration first:")
        print("python calibration/calibrate.py\n")

        sys.exit(1)


# MAIN CLI ENTRY POINT
def main():

    parser = argparse.ArgumentParser(

        description="Vision-Guided Robot Pick and Place System",

        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument(
        "command",
        choices=["detect"],
        help="Command to run"
    )

    parser.add_argument(
        "--mode",
        choices=["plan", "execute"],
        default="plan",
        help="Plan = simulate, Execute = move robot"
    )

    parser.add_argument(
        "--color",
        choices=["any", "red", "green", "blue", "yellow"],
        default="any",
        help="Filter objects by color"
    )

    args = parser.parse_args()

    # Check calibration exists
    check_calibration()

    # Run command
    if args.command == "detect":

        run_detect(
            mode=args.mode,
            color=args.color
        )


# PROGRAM ENTRY
if __name__ == "__main__":
    main()
