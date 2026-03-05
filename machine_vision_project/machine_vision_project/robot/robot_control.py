from .dobot_controller import (
    ConnectRobot,
    StartFeedbackThread,
    SetupRobot,
    MoveJ,
    MoveL,
    WaitArrive,
    ControlDigitalOutput,
    DisconnectRobot
)

from time import sleep

ROBOT_IP = "192.168.1.6"

dashboard = None
move = None
feed = None
feed_thread = None


def robot_connect():
    global dashboard, move, feed, feed_thread

    print("Connecting to robot...")
    dashboard, move, feed = ConnectRobot(ip=ROBOT_IP, timeout_s=5.0)
    feed_thread = StartFeedbackThread(feed)
    SetupRobot(dashboard, speed_ratio=40, acc_ratio=40)
    print("Robot ready")


def robot_disconnect():
    global dashboard, move, feed, feed_thread

    print("Disconnecting robot...")
    DisconnectRobot(dashboard, move, feed, feed_thread)
    print("Robot disconnected")


def pick_one(target_xy):

    global dashboard, move

    X, Y = target_xy

    # Safer workspace heights
    SAFE_Z = -110
    PICK_Z = -156.5
    R_PICK = 0

    # Box coordinates
    BOX_X = 248.44
    BOX_Y = -246.10
    BOX_SAFE_Z = -80
    BOX_DROP_Z = -110
    BOX_R = 98.48

    # Vacuum configuration
    VACUUM_SUCTION_DO = 1
    VACUUM_BLOW_DO = 2

    print("\n==============================")
    print(f"Starting pick cycle at X={X:.2f}, Y={Y:.2f}")
    print("==============================")

    # Move to safe height first using joint motion
    print("Moving above object using MoveJ...")
    MoveJ(move, [X, Y, SAFE_Z, R_PICK])
    WaitArrive([X, Y, SAFE_Z, R_PICK], tolerance=2.0)

    # Move straight down to pick
    print("Moving down to object...")
    MoveL(move, [X, Y, PICK_Z, R_PICK])
    WaitArrive([X, Y, PICK_Z, R_PICK], tolerance=2.0)

    # Activate suction
    print("Activating vacuum suction")
    ControlDigitalOutput(dashboard, VACUUM_BLOW_DO, 0)
    ControlDigitalOutput(dashboard, VACUUM_SUCTION_DO, 1)
    sleep(0.7)

    # Lift object safely
    print("Lifting object...")
    MoveL(move, [X, Y, SAFE_Z, R_PICK])
    WaitArrive([X, Y, SAFE_Z, R_PICK], tolerance=2.0)

    # Travel to box using joint motion
    print("Moving above box using MoveJ...")
    MoveJ(move, [BOX_X, BOX_Y, BOX_SAFE_Z, BOX_R])
    WaitArrive([BOX_X, BOX_Y, BOX_SAFE_Z, BOX_R], tolerance=2.0)

    # Move down into box
    print("Lowering into box...")
    MoveL(move, [BOX_X, BOX_Y, BOX_DROP_Z, BOX_R])
    WaitArrive([BOX_X, BOX_Y, BOX_DROP_Z, BOX_R], tolerance=2.0)

    # Release object
    print("Releasing object")
    ControlDigitalOutput(dashboard, VACUUM_SUCTION_DO, 0)
    ControlDigitalOutput(dashboard, VACUUM_BLOW_DO, 1)
    sleep(0.5)
    ControlDigitalOutput(dashboard, VACUUM_BLOW_DO, 0)

    # Move up safely
    print("Moving up from box...")
    MoveL(move, [BOX_X, BOX_Y, BOX_SAFE_Z, BOX_R])
    WaitArrive([BOX_X, BOX_Y, BOX_SAFE_Z, BOX_R], tolerance=2.0)

    sleep(0.5)

    print("Pick and place completed successfully")